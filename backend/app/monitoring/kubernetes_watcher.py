import os
import json
import time
from datetime import datetime
from kubernetes import client, config

def init_kubernetes():
    try:
        config.load_kube_config()
    except Exception as e:
        print(f"Error loading kubeconfig: {e}")
        return False
    return True

def collect_pod_evidence(namespace, pod_name):
    v1 = client.CoreV1Api()
    
    evidence = {
        "timestamp": datetime.utcnow().isoformat(),
        "namespace": namespace,
        "pod_name": pod_name,
        "logs": "",
        "events": [],
        "pod_spec": {}
    }

    # 1. Get Pod Logs
    try:
        logs = v1.read_namespaced_pod_log(name=pod_name, namespace=namespace, previous=True)
        evidence["logs"] = logs[-2000:] 
    except Exception:
        try:
            logs = v1.read_namespaced_pod_log(name=pod_name, namespace=namespace)
            evidence["logs"] = logs[-2000:]
        except Exception as e:
            evidence["logs"] = f"Could not fetch logs: {e}"

    # 2. Get Events
    try:
        events = v1.list_namespaced_event(namespace=namespace, field_selector=f"involvedObject.name={pod_name}")
        for event in events.items:
            evidence["events"].append({
                "type": event.type,
                "reason": event.reason,
                "message": event.message
            })
    except Exception as e:
        evidence["events"].append({"error": str(e)})

    # 3. Get Pod Spec (YAML)
    try:
        pod = v1.read_namespaced_pod(name=pod_name, namespace=namespace)
        evidence["pod_spec"] = pod.to_dict()
    except Exception as e:
        evidence["pod_spec"] = {"error": str(e)}

    return evidence

def sync_cluster_state_to_mongodb(namespace="default"):
    """Synchronizes live Kubernetes pod health, restarts, and status to MongoDB."""
    if not init_kubernetes():
        return
    try:
        from app.db.database import get_collection
        state_col = get_collection("k8s_cluster_state")
        v1 = client.CoreV1Api()
        pods = v1.list_namespaced_pod(namespace)
        
        for pod in pods.items:
            restarts = 0
            container_status = "Unknown"
            if pod.status.container_statuses:
                for cs in pod.status.container_statuses:
                    restarts += cs.restart_count
                    if cs.state.running:
                        container_status = "Running"
                    elif cs.state.waiting:
                        container_status = cs.state.waiting.reason or "Waiting"
                    elif cs.state.terminated:
                        container_status = f"Terminated ({cs.state.terminated.exit_code})"

            doc = {
                "pod_name": pod.metadata.name,
                "namespace": namespace,
                "phase": pod.status.phase,
                "container_status": container_status,
                "restarts": restarts,
                "pod_ip": pod.status.pod_ip or "Pending",
                "node_name": pod.spec.node_name or "minikube",
                "updated_at": datetime.utcnow().isoformat()
            }
            state_col.update_one({"pod_name": doc["pod_name"]}, {"$set": doc}, upsert=True)
        print(f"[K8s->MongoDB] Synchronized {len(pods.items)} pods to MongoDB 'k8s_cluster_state' collection.")
    except Exception as e:
        print(f"[K8s->MongoDB] State sync note: {e}")

def check_for_failures_once(namespace="default"):
    if not init_kubernetes():
        return

    # 1. Sync live cluster state to MongoDB
    sync_cluster_state_to_mongodb(namespace)

    v1 = client.CoreV1Api()
    print(f"Checking for pod failures in namespace '{namespace}'...")

    try:
        pods = v1.list_namespaced_pod(namespace)
        for pod in pods.items:
            has_error = False
            reason = "Unknown"
            if pod.status.container_statuses:
                for cs in pod.status.container_statuses:
                    if cs.state.waiting and cs.state.waiting.reason in ['CrashLoopBackOff', 'ErrImagePull', 'ImagePullBackOff', 'ErrImageNeverPull']:
                        has_error = True
                        reason = cs.state.waiting.reason
                    elif cs.state.terminated and cs.state.terminated.exit_code != 0:
                        has_error = True
                        reason = f"Terminated with exit code {cs.state.terminated.exit_code}"

            if pod.status.phase == "Failed" or has_error:
                print(f"Detected failure in Pod {pod.metadata.name}: {reason}")
                
                incident_dir = os.path.join(os.path.dirname(__file__), '..', 'incidents', 'data')
                filepath = os.path.join(incident_dir, f"incident_{pod.metadata.name}_{int(time.time())}.json")
                
                evidence = collect_pod_evidence(namespace, pod.metadata.name)
                evidence["failure_reason"] = reason
                
                with open(filepath, 'w') as f:
                    json.dump(evidence, f, indent=2, default=str)
                
                print(f"Evidence collected and saved to {filepath}")

                # Also log to MongoDB 'k8s_events' collection
                try:
                    from app.db.database import get_collection
                    events_col = get_collection("k8s_events")
                    events_col.insert_one({
                        "pod_name": pod.metadata.name,
                        "namespace": namespace,
                        "failure_reason": reason,
                        "timestamp": datetime.utcnow().isoformat(),
                        "evidence_summary": {
                            "events_count": len(evidence.get("events", [])),
                            "logs_preview": (evidence.get("logs") or "")[:200]
                        }
                    })
                    print("[K8s->MongoDB] Recorded incident event in MongoDB 'k8s_events' collection.")
                except Exception as ex:
                    print(f"[K8s->MongoDB] Event log note: {ex}")
    except Exception as e:
        print(f"Error checking pods: {e}")

if __name__ == "__main__":
    check_for_failures_once()
