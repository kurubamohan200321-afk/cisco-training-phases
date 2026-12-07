from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from .models import DeviceRow, AlertRow
class SQLAlchemyDeviceRepository:
    def __init__(self,session:Session): self.session=session
    @staticmethod
    def device_dict(row): return {"device_id":row.device_id,"name":row.name,"device_type":row.device_type,"ip_address":row.ip_address,"status":row.status}
    def get_device(self,device_id):
        row=self.session.get(DeviceRow,device_id); return self.device_dict(row) if row else None
    def list_devices(self): return [self.device_dict(r) for r in self.session.scalars(select(DeviceRow).order_by(DeviceRow.device_id)).all()]
    def add_device(self,data):
        row=DeviceRow(**data); self.session.add(row); self.session.flush(); return self.device_dict(row)
    def update_status(self,device_id,status):
        row=self.session.get(DeviceRow,device_id); row.status=status; self.session.flush(); return self.device_dict(row)
    def add_alert(self,device_id,message):
        self.session.add(AlertRow(device_id=device_id,message=message,timestamp=datetime.now(timezone.utc))); self.session.flush()
    def list_alerts(self):
        rows=self.session.scalars(select(AlertRow).order_by(AlertRow.id)).all()
        return [{"id":r.id,"device_id":r.device_id,"message":r.message,"timestamp":r.timestamp} for r in rows]
