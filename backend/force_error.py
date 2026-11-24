import json
import time
import sys
import os

sys.path.append(os.path.dirname(__file__))
from app.db.database import get_collection

dummy_diagnosis = {
    "failure_type": "ErrImageNeverPull",
    "root_cause": "The developer specified 'crashing-dummy-image-v1' which does not exist in the container registry.",
    "proposed_fix": "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: demo-app\nspec:\n  template:\n    spec:\n      containers:\n      - name: demo-app\n        image: demo-app:latest  # Reverted to valid image",
    "confidence": 0.99,
    "policy_decision": {
        "action": "HUMAN_APPROVAL",
        "reason": "Image replacement requires manual sign-off for safety."
    }
}

incident_id = f"demo-app-crash-{int(time.time())}"
timestamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())

incidents = get_collection("incidents")
incidents.update_one(
    {"id": incident_id},
    {"$set": {
        "id": incident_id,
        "pod_name": "demo-app-9x8y7z-dummy",
        "failure_reason": "ErrImageNeverPull",
        "diagnosis": dummy_diagnosis,
        "resolved": False,
        "timestamp": timestamp
    }},
    upsert=True
)

print("Successfully injected dummy crash directly into MongoDB Atlas!")

try:
    import sys, os
    sys.path.append(os.path.dirname(__file__))
    from app.integrations.slack_bot import send_slack_alert
    send_slack_alert(incident_id, "demo-app-9x8y7z-dummy", dummy_diagnosis)
    print("Dispatched Slack notification simultaneously!")
except Exception as e:
    print(f"Slack alert failed: {e}")
