from tempfile import NamedTemporaryFile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db import Base
from app.models import DeviceRow
with NamedTemporaryFile(suffix=".db") as f:
 engine=create_engine(f"sqlite:///{f.name}"); Base.metadata.create_all(engine); Session=sessionmaker(engine)
 with Session() as s:
  s.add(DeviceRow(device_id="DEMO-1",name="Demo router",device_type="router",ip_address="192.0.2.1",status="online")); s.commit(); print("CREATE: inserted DEMO-1")
  print("READ:",s.get(DeviceRow,"DEMO-1").name); s.get(DeviceRow,"DEMO-1").status="offline"; s.commit(); print("UPDATE: marked offline")
  s.delete(s.get(DeviceRow,"DEMO-1")); s.commit(); print("DELETE: removed demo row")
 engine.dispose()
