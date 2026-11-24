import os

def fix_yaml_value(filepath, old_val, new_val):
    if not os.path.exists(filepath):
        return False, f"File {filepath} not found."
    with open(filepath, 'r') as f:
        content = f.read()
    new_content = content.replace(str(old_val), str(new_val))
    if new_content == content:
        return False, "No changes made."
    with open(filepath, 'w') as f:
        f.write(new_content)
    return True, f"Updated {old_val} to {new_val}"

def execute_remediation(diagnosis: dict, project_root: str):
    failure_type = str(diagnosis.get("failure_type", "")).upper()
    yaml_path = os.path.join(project_root, "k8s", "config", "demo-app-deployment.yaml")
    
    if "PORT" in failure_type or "PROBE" in failure_type:
        return fix_yaml_value(yaml_path, "8080", "8000")
    elif "IMAGE" in failure_type or "PULL" in failure_type:
        return fix_yaml_value(yaml_path, "demo-app:broken_typo", "demo-app:latest")
        
    
    elif "CRASH" in failure_type or "COMMAND" in failure_type:
        return fix_yaml_value(yaml_path, 'command: ["/bin/sh", "-c", "fake-command"]', "")

    return False, f"No automated script available for {failure_type}"
