from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.models import AlertResponse, DeviceResponse


class SQLAlchemyDeviceRepository:
    """SQLite implementation of the DeviceRepository contract."""

    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _device(row: DeviceRow) -> DeviceResponse:
        return DeviceResponse(
            device_id=row.device_id, name=row.name, device_type=row.device_type,
            ip_address=row.ip_address, status=row.status,
        )

    @staticmethod
    def _alert(row: AlertRow) -> AlertResponse:
        timestamp = row.timestamp
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        return AlertResponse(
            device_id=row.device_id, message=row.message, timestamp=timestamp.isoformat()
        )

    def add_device(self, device: DeviceResponse) -> DeviceResponse:
        row = DeviceRow(**device.model_dump())
        self.session.add(row)
        self.session.flush()
        return self._device(row)

    def get_device(self, device_id: str) -> DeviceResponse | None:
        row = self.session.get(DeviceRow, device_id)
        return self._device(row) if row else None

    def list_devices(self) -> list[DeviceResponse]:
        rows = self.session.scalars(select(DeviceRow).order_by(DeviceRow.device_id)).all()
        return [self._device(row) for row in rows]

    def update_status(self, device_id: str, status: str) -> DeviceResponse:
        row = self.session.get(DeviceRow, device_id)
        if row is None:
            raise LookupError(f"Device {device_id} was not found")
        row.status = status
        self.session.flush()
        return self._device(row)

    def save_alert(self, alert: AlertResponse) -> AlertResponse:
        timestamp = datetime.fromisoformat(alert.timestamp.replace("Z", "+00:00"))
        row = AlertRow(device_id=alert.device_id, message=alert.message, timestamp=timestamp)
        self.session.add(row)
        self.session.flush()
        return self._alert(row)

    def list_alerts(self) -> list[AlertResponse]:
        rows = self.session.scalars(select(AlertRow).order_by(AlertRow.id)).all()
        return [self._alert(row) for row in rows]
