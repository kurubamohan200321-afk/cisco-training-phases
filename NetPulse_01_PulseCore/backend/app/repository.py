from datetime import datetime, timezone
class InMemoryDeviceRepository:
    def __init__(self): self.devices={}; self.alerts=[]; self.next_alert_id=1
    def get_device(self,device_id): return self.devices.get(device_id)
    def list_devices(self): return list(self.devices.values())
    def add_device(self,data):
        item=dict(data); item["ip_address"]=str(item["ip_address"]); self.devices[item["device_id"]]=item; return item
    def update_status(self,device_id,status): self.devices[device_id]["status"]=status; return self.devices[device_id]
    def add_alert(self,device_id,message):
        self.alerts.append({"id":self.next_alert_id,"device_id":device_id,"message":message,"timestamp":datetime.now(timezone.utc)}); self.next_alert_id+=1
    def list_alerts(self): return list(self.alerts)
