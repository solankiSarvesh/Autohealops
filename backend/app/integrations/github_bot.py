import os
import json
import time
from app.diagnosis import llm_engine

MOCK_PRS = [
    {
        "id": "PR-42",
        "title": "Update API Port Configuration",
        "author": "dev-user",
        "status": "CI_FAILED",
        "error_logs": "Error: bind EADDRINUSE 0.0.0.0:80\nExited with code 1",
        "diff": "- containerPort: 8000\n+ containerPort: 80",
        "ai_review": None
    },
    {
        "id": "PR-43",
        "title": "Add new redis cache",
        "author": "backend-team",
        "status": "CI_FAILED",
        "error_logs": "ModuleNotFoundError: No module named 'redis'",
        "diff": "+ import redis\n+ cache = redis.Redis(host='localhost')",
        "ai_review": None
    }
]

def get_prs():
    return MOCK_PRS

def review_pr(pr_id: str):
    pr = next((p for p in MOCK_PRS if p["id"] == pr_id), None)
    if not pr:
        return {"error": "PR not found"}
        
    incident_data = {
        "pod_name": f"GitHub Actions {pr_id}",
        "failure_reason": pr["status"],
        "logs": pr["error_logs"],
        "yaml_config": pr["diff"]
    }
    
    # Run through the same LLM engine!
    diagnosis = llm_engine.diagnose_incident(incident_data)
    
    pr["ai_review"] = diagnosis.get("diagnosis", {})
    return pr
