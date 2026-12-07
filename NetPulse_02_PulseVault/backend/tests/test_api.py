def test_health(client):
    r=client.get('/health'); assert r.status_code==200 and r.json()['status']=='ok'

def test_device_workflow(client):
    device={"device_id":"TST-RTR-900","name":"Test Router","device_type":"router","ip_address":"192.0.2.10","status":"online"}
    r=client.post('/devices',json=device); assert r.status_code==201
    summary=client.get('/devices/summary').json(); assert summary['total_devices']==1 and summary['online_count']==1 and summary['device_types']==['router']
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


def test_database_rollback_is_atomic(tmp_path):
    from sqlalchemy import create_engine, select
    from sqlalchemy.orm import sessionmaker
    from app.db import Base
    from app.models import DeviceRow, AlertRow
    engine=create_engine(f"sqlite:///{tmp_path / 'rollback.db'}")
    Base.metadata.create_all(engine); Session=sessionmaker(bind=engine)
    with Session() as session:
        session.add(DeviceRow(device_id='ROLLBACK-1',name='Rollback Router',device_type='router',ip_address='192.0.2.20',status='online')); session.commit()
    try:
        with Session() as session:
            row=session.get(DeviceRow,'ROLLBACK-1'); row.status='offline'
            session.add(AlertRow(device_id='ROLLBACK-1',message='simulated offline alert'))
            session.flush(); session.rollback()
        with Session() as verify:
            assert verify.get(DeviceRow,'ROLLBACK-1').status=='online'
            assert verify.scalars(select(AlertRow)).all()==[]
    finally: engine.dispose()
