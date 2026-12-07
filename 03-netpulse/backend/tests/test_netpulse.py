import asyncio
import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import get_session
from app.db.models import Base
from app.logging_config import redact_sensitive
from app.main import create_app
from app.models import DeviceCreate
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService


@pytest.fixture
def test_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def client(test_engine):
    TestSession = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)

    def override_get_session():
        session = TestSession()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    application = create_app(test_engine)
    application.dependency_overrides[get_session] = override_get_session
    with TestClient(application) as test_client:
        yield test_client
    application.dependency_overrides.clear()


def payload(device_id="RTR-101", status="online"):
    return {
        "device_id": device_id,
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": status,
    }


def test_crud_summary_and_single_offline_alert(client):
    created = client.post("/devices", json=payload())
    assert created.status_code == 201
    assert client.get("/devices/RTR-101").status_code == 200
    assert client.get("/devices/summary").json() == {
        "total_devices": 1, "online_count": 1, "offline_count": 0,
        "device_types": ["router"],
    }
    first = client.patch("/devices/RTR-101/status", json={"status": "offline"})
    second = client.patch("/devices/RTR-101/status", json={"status": "offline"})
    assert first.status_code == second.status_code == 200
    assert len(client.get("/alerts").json()) == 1
    assert client.get("/devices/summary").json()["offline_count"] == 1


def test_duplicate_missing_and_validation_status_codes(client):
    assert client.post("/devices", json=payload()).status_code == 201
    assert client.post("/devices", json=payload()).status_code == 409
    assert client.get("/devices/unknown").status_code == 404
    invalid = {**payload("BAD-IP"), "ip_address": "not-ip"}
    assert client.post("/devices", json=invalid).status_code == 422


def test_probe_is_simulated_and_does_not_change_status_or_alerts(client):
    client.post("/devices", json=payload())
    result = client.get("/devices/RTR-101/probe")
    assert result.json() == {"device_id": "RTR-101", "reachable": True, "simulated": True}
    assert client.get("/devices/RTR-101").json()["status"] == "online"
    assert client.get("/alerts").json() == []


def test_request_id_supplied_generated_and_invalid(client):
    supplied = client.get("/health", headers={"X-Request-ID": "trace_401-abc"})
    assert supplied.headers["X-Request-ID"] == "trace_401-abc"
    generated = client.get("/health")
    assert len(generated.headers["X-Request-ID"]) == 32
    invalid = client.get("/health", headers={"X-Request-ID": "bad id with spaces"})
    assert invalid.headers["X-Request-ID"] != "bad id with spaces"


def test_request_id_correlates_status_and_alert_events(client, capfd):
    client.post("/devices", json=payload("RTR-TRACE"))
    response = client.patch(
        "/devices/RTR-TRACE/status", json={"status": "offline"},
        headers={"X-Request-ID": "lab-trace-401"},
    )
    assert response.headers["X-Request-ID"] == "lab-trace-401"
    output = capfd.readouterr().out
    records = [json.loads(line) for line in output.splitlines() if line.startswith("{")]
    matching = [record for record in records if record.get("request_id") == "lab-trace-401"]
    events = {record.get("event") for record in matching}
    assert {"device_status_changed", "offline_alert_created", "request_completed"} <= events


def test_rollback_keeps_device_and_alert_unchanged(test_engine):
    TestSession = sessionmaker(bind=test_engine, expire_on_commit=False)
    with TestSession() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register(DeviceCreate(**payload("RTR-ROLLBACK")))
        session.commit()
        try:
            service.update_status("RTR-ROLLBACK", "offline")
            raise RuntimeError("simulate failure before unit-of-work commit")
        except RuntimeError:
            session.rollback()

    with TestSession() as verify:
        service = DeviceService(SQLAlchemyDeviceRepository(verify))
        assert service.get("RTR-ROLLBACK").status == "online"
        assert service.list_alerts() == []


def test_redaction_masks_exact_sensitive_keys():
    event = {"event": "demo", "token": "DEMO-DO-NOT-USE", "API_KEY": "fake-key", "device_id": "RTR-TEST"}
    redacted = redact_sensitive(None, "info", event)
    assert redacted["token"] == "***"
    assert redacted["API_KEY"] == "***"
    assert redacted["device_id"] == "RTR-TEST"
    assert "DEMO-DO-NOT-USE" not in json.dumps(redacted)


def test_simulated_probe_is_async():
    from app.services.probe import simulate_device_probe
    result = asyncio.run(simulate_device_probe("RTR-ASYNC"))
    assert result == {"device_id": "RTR-ASYNC", "reachable": True, "simulated": True}
