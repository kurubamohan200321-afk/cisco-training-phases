import json
from app.logging_config import redact_sensitive
def test_redaction_masks_exact_sensitive_fields():
    result=redact_sensitive(None,None,{"event":"demo","token":"DEMO-DO-NOT-USE","device_id":"RTR-TEST","api_key":"x"})
    assert result["token"]=="***" and result["api_key"]=="***" and result["device_id"]=="RTR-TEST"
