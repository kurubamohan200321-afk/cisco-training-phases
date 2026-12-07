import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.db import Base, get_session
from app.main import app

@pytest.fixture
def client(tmp_path):
    db_path=tmp_path / "isolated_test.db"
    engine=create_engine(f"sqlite:///{db_path}",connect_args={"check_same_thread":False})
    TestingSession=sessionmaker(bind=engine,autoflush=False,autocommit=False)
    Base.metadata.create_all(bind=engine)
    def override_get_session():
        session=TestingSession()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    app.dependency_overrides[get_session]=override_get_session
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
