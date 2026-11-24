import json

REMEDIATION_REGISTRY = {
    "PORT_MISMATCH": {"allowed": True, "max_risk": ["LOW", "MEDIUM"]},
    "IMAGE_TAG_MISMATCH": {"allowed": True, "max_risk": ["LOW"]},
    "ERRIMAGENEVERPULL": {"allowed": True, "max_risk": ["LOW", "MEDIUM"]},
    "IMAGE_ERROR": {"allowed": True, "max_risk": ["LOW", "MEDIUM"]},
    "READINESS_PROBE_CONFIGURATION": {"allowed": True, "max_risk": ["LOW", "MEDIUM"]},
    "MISSING_DEPENDENCY": {"allowed": True, "max_risk": ["LOW", "MEDIUM"]},
    "BUSINESS_LOGIC_ERROR": {"allowed": False, "max_risk": []}
}

def evaluate_safety(diagnosis: dict) -> dict:
    failure_type = str(diagnosis.get("failure_type", "UNKNOWN")).upper()
    risk = str(diagnosis.get("risk", "HIGH")).upper()
    
    # Safely parse confidence
    conf_raw = diagnosis.get("confidence", 0.0)
    try:
        if isinstance(conf_raw, str):
            conf_raw = conf_raw.replace('%', '')
            confidence = float(conf_raw)
            if confidence > 1.0:
                confidence = confidence / 100.0
        else:
            confidence = float(conf_raw)
    except:
        confidence = 0.0
    
    # Map raw strings to registry entries if possible
    policy = None
    for key, val in REMEDIATION_REGISTRY.items():
        if key in failure_type or failure_type in key:
            policy = val
            break
            
    # Explicit override for common LLM variations
    if not policy and ("IMAGE" in failure_type or "PULL" in failure_type):
        policy = REMEDIATION_REGISTRY["ERRIMAGENEVERPULL"]
    
    decision = {
        "action": "EXPLANATION_ONLY",
        "reason": "Default safety fallback",
        "requires_approval": False
    }
    
    if confidence < 0.7:
        decision["reason"] = f"Confidence ({confidence}) is too low for automation. Threshold is 0.70."
        return decision
        
    if not policy or not policy["allowed"]:
        decision["reason"] = f"Failure type '{failure_type}' is not allowlisted for automated remediation."
        decision["action"] = "HUMAN_APPROVAL" 
        decision["requires_approval"] = True
        return decision
        
    if risk not in policy["max_risk"]:
        decision["reason"] = f"Risk level {risk} exceeds allowed threshold for {failure_type}."
        decision["action"] = "HUMAN_APPROVAL"
        decision["requires_approval"] = True
        return decision
        
    if risk == "MEDIUM":
        decision["action"] = "HUMAN_APPROVAL"
        decision["requires_approval"] = True
        decision["reason"] = "Medium risk remediation requires human sign-off."
        return decision
        
    # LOW risk, allowed, and high confidence.
    decision["action"] = "AUTO_FIX"
    decision["requires_approval"] = False
    decision["reason"] = "Criteria met for safe automatic remediation."
    
    return decision
