import subprocess
import time

def validate_deployment(project_root: str, deployment_name: str = "demo-app", timeout: int = 60) -> bool:
    print(f"Applying new configuration for {deployment_name}...")
    
    yaml_path = f"{project_root}/k8s/config/{deployment_name}-deployment.yaml"
    
    # 1. Apply changes
    try:
        subprocess.run(["kubectl", "apply", "-f", yaml_path], check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        print(f"Failed to apply yaml: {e.stderr.decode()}")
        return False
        
    # 2. Wait for rollout
    print(f"Waiting for rollout to finish (timeout {timeout}s)...")
    try:
        subprocess.run(
            ["kubectl", "rollout", "status", f"deployment/{deployment_name}", f"--timeout={timeout}s"], 
            check=True, 
            capture_output=True
        )
        print("Rollout successful!")
        return True
    except subprocess.CalledProcessError:
        print("Rollout failed or timed out!")
        return False

if __name__ == "__main__":
    # Mock test
    print("Validator module ready.")
