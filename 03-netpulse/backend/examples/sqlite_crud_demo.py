from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Base, DeviceRow


def main() -> None:
    with TemporaryDirectory() as directory:
        database_path = Path(directory) / "crud-demo.db"
        demo_engine = create_engine(f"sqlite:///{database_path}")
        Base.metadata.create_all(demo_engine)

        with Session(demo_engine) as session:
            session.add(DeviceRow(
                device_id="CRUD-DEMO-1", name="Demo Router", device_type="router",
                ip_address="192.0.2.10", status="online",
            ))
            session.commit()
            print("CREATE: inserted CRUD-DEMO-1")

            device = session.get(DeviceRow, "CRUD-DEMO-1")
            print("READ:", device.device_id, device.name)

            device.status = "offline"
            session.commit()
            print("UPDATE: status changed to offline")

            session.delete(device)
            session.commit()
            print("DELETE: removed the sample row from the temporary database")

        demo_engine.dispose()


if __name__ == "__main__":
    main()
