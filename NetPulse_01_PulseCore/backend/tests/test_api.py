from fastapi.testclient import TestClient
from app.main import app

def test_health():
    with TestClient(app) as client:
        r=client.get('/health'); assert r.status_code==200 and r.json()['status']=='ok'

def test_device_workflow():
    with TestClient(app) as client:
        device={"device_id":"TST-RTR-900","name":"Test Router","device_type":"router","ip_address":"192.0.2.10","status":"online"}
        r=client.post('/devices',json=device)
        if r.status_code==409: device['device_id']='TST-RTR-901'; r=client.post('/devices',json=device)
        assert r.status_code==201
        assert client.get('/devices/summary').json()['total_devices'] >= 1
        assert client.patch(f"/devices/{device['device_id']}/status",json={"status":"offline"}).status_code==200
        alerts=client.get('/alerts').json(); assert any(a['device_id']==device['device_id'] for a in alerts)
        before=len([a for a in alerts if a['device_id']==device['device_id']])
        client.patch(f"/devices/{device['device_id']}/status",json={"status":"offline"})
        after=len([a for a in client.get('/alerts').json() if a['device_id']==device['device_id']])
        assert before==after
        p=client.get(f"/devices/{device['device_id']}/probe"); assert p.status_code==200 and p.json()['simulated'] is True

def test_duplicate_and_missing():
    with TestClient(app) as client:
        d={"device_id":"TST-DUP-910","name":"Duplicate Test","device_type":"switch","ip_address":"192.0.2.11","status":"online"}
        first=client.post('/devices',json=d)
        if first.status_code==201: assert client.post('/devices',json=d).status_code==409
        assert client.get('/devices/NO-SUCH-DEVICE').status_code==404
