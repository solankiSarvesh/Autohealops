import subprocess
import shutil

def backup_file(filepath: str):
    shutil.copy2(filepath, f"{filepath}.backup")

def restore_file(filepath: str):
    backup_path = f"{filepath}.backup"
    if os.path.exists(backup_path):
        shutil.copy2(backup_path, filepath)
        
def rollback_deployment(project_root: str, deployment_name: str = "demo-app"):
    print("Executing rollback...")
    yaml_path = f"{project_root}/k8s/config/{deployment_name}-deployment.yaml"
    
    import os
    if os.path.exists(f"{yaml_path}.backup"):
        shutil.copy2(f"{yaml_path}.backup", yaml_path)
        print("Restored YAML file from backup.")
        
    try:
        # We can also just tell K8s to undo the rollout
        subprocess.run(["kubectl", "rollout", "undo", f"deployment/{deployment_name}"], check=True, capture_output=True)
        print("Kubernetes rollout undone successfully.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Rollback failed: {e.stderr.decode()}")
        return False

if __name__ == "__main__":
    print("Rollback module ready.")
