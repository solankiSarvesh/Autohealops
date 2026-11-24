import os
import time
import json
import glob
import shutil

from app.monitoring import kubernetes_watcher
from app.diagnosis import llm_engine
from app.policies import safety_engine
from app.remediation import auto_fixer
from app.validation import validator
from app.remediation import rollback
from app.incidents import memory

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
INCIDENTS_DIR = os.path.join(os.path.dirname(__file__), "incidents", "data")
PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "incidents", "processed")

os.makedirs(INCIDENTS_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)

def run_loop():
    print("Starting AutoHealOps Orchestrator...")
    # Initialize k8s config once
    kubernetes_watcher.init_kubernetes()
    
    while True:
        try:
            kubernetes_watcher.check_for_failures_once()
            
            incident_files = glob.glob(f"{INCIDENTS_DIR}/*.json")
            for file in incident_files:
                print(f"\n--- Processing Incident: {os.path.basename(file)} ---")
                with open(file, 'r') as f:
                    incident_data = json.load(f)
                    
                diagnosis_report = llm_engine.diagnose_incident(incident_data)
                diagnosis = diagnosis_report.get("diagnosis", {})
                
                decision = safety_engine.evaluate_safety(diagnosis)
                print(f"Policy Decision: {decision['action']} - {decision['reason']}")
                
                full_report = {
                    "incident": incident_data,
                    "diagnosis": diagnosis,
                    "policy_decision": decision,
                    "remediation_attempted": False,
                    "validation_successful": False
                }
                
                if decision["action"] == "AUTO_FIX":
                    print("Executing Auto-Fix...")
                    full_report["remediation_attempted"] = True
                    
                    yaml_path = os.path.join(PROJECT_ROOT, "k8s", "config", "demo-app-deployment.yaml")
                    rollback.backup_file(yaml_path)
                    
                    success, msg = auto_fixer.execute_remediation(diagnosis, PROJECT_ROOT)
                    print(f"Auto-Fix result: {msg}")
                    
                    if success:
                        print("Validating fix...")
                        is_valid = validator.validate_deployment(PROJECT_ROOT, "demo-app")
                        full_report["validation_successful"] = is_valid
                        
                        if not is_valid:
                            print("Validation failed! Triggering rollback...")
                            rollback.rollback_deployment(PROJECT_ROOT, "demo-app")
                        else:
                            print("Recovery Successful!")
                
                incident_id = incident_data.get("pod_name", str(int(time.time())))
                final_success = full_report.get("validation_successful", False)
                memory.save_incident_result(PROJECT_ROOT, incident_id, full_report, final_success)
                
                shutil.move(file, os.path.join(PROCESSED_DIR, os.path.basename(file)))
                
        except Exception as e:
            print(f"Orchestrator error: {e}")
            
        time.sleep(15)

if __name__ == "__main__":
    run_loop()
