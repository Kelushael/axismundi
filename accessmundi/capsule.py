import base64
import json

def encode(data: dict) -> str:
    """Freezes intent into a Capsule."""
    json_bytes = json.dumps(data).encode('utf-8')
    return base64.b64encode(json_bytes).decode('utf-8')

def decode(capsule_str: str) -> dict:
    """Thaws a Capsule back into intent."""
    try:
        json_bytes = base64.b64decode(capsule_str)
        return json.loads(json_bytes.decode('utf-8'))
    except:
        return {"error": "Invalid Capsule Structure"}