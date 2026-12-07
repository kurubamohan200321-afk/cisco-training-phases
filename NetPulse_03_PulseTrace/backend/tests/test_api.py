def test_health(client):
    r=client.get('/health'); assert r.status_code==200 and r.json()['status']=='ok'

def test_device_workflow(client):
    device={"device_id":"TST-RTR-900","name":"Test Router","device_type":"router","ip_address":"192.0.2.10","status":"online"}
    r=client.post('/devices',json=device); assert r.status_code==201
    assert client.get('/devices/summary').json()['total_devices']==1
    assert client.patch(f"/devices/{device['device_id']}/status",json={"status":"offline"}).status_code==200
    alerts=client.get('/alerts').json(); assert len(alerts)==1 and alerts[0]['device_id']==device['device_id']
    client.patch(f"/devices/{device['device_id']}/status",json={"status":"offline"})
    assert len(client.get('/alerts').json())==1
    p=client.get(f"/devices/{device['device_id']}/probe"); assert p.status_code==200 and p.json()['simulated'] is True

def test_duplicate_and_missing(client):
    d={"device_id":"TST-DUP-910","name":"Duplicate Test","device_type":"switch","ip_address":"192.0.2.11","status":"online"}
    assert client.post('/devices',json=d).status_code==201
    assert client.post('/devices',json=d).status_code==409
    assert client.get('/devices/NO-SUCH-DEVICE').status_code==404


def test_request_id_is_returned_and_validated(client):
    supplied=client.get('/health',headers={'X-Request-ID':'lab-trace-401'})
    assert supplied.headers['x-request-id']=='lab-trace-401'
    generated=client.get('/health')
    assert 1 <= len(generated.headers['x-request-id']) <= 64
    invalid=client.get('/health',headers={'X-Request-ID':'bad value with spaces'})
    assert invalid.headers['x-request-id']!='bad value with spaces'
