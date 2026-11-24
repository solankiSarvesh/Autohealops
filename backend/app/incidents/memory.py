import os
import json
import time
from app.db import database

def save_incident_result(project_root: str, incident_id: str, full_report: dict, success: bool):
    incidents = database.get_collection("incidents")
    
    pod_name = full_report.get("incident", {}).get("pod_name", "Unknown")
    failure_reason = full_report.get("incident", {}).get("failure_reason", "Unknown")
    diag_copy = full_report.get("diagnosis", {}).copy()
    diag_copy["policy_decision"] = full_report.get("policy_decision", {})
    
    doc = {
        "id": incident_id,
        "pod_name": pod_name,
        "failure_reason": failure_reason,
        "diagnosis": diag_copy,
        "resolved": success,
        "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    }
    
    try:
        incidents.update_one({"id": incident_id}, {"$set": doc}, upsert=True)
        print(f"Incident {incident_id} saved to MongoDB Atlas database.")
    except Exception as e:
        print(f"Failed to save to db: {e}")

    # Automatically and simultaneously dispatch mobile alert to Slack if action is required!
    if not success:
        try:
            from app.integrations.slack_bot import send_slack_alert
            send_slack_alert(incident_id, pod_name, diag_copy)
        except Exception as e:
            print(f"[SlackAlert] Error dispatching alert for incident {incident_id}: {e}")
