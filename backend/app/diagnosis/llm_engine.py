import requests
import json
import re

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"

def diagnose_incident(incident_data: dict) -> dict:
    prompt = f"""
You are an expert AIOps Kubernetes assistant.
Analyze the following Kubernetes incident:

Pod Name: {incident_data.get('pod_name')}
Failure Reason: {incident_data.get('failure_reason')}
Logs: 
{incident_data.get('logs')}

YAML Configuration:
{incident_data.get('yaml_config')}

Based on the evidence, determine the root cause and propose a fix.
Provide your response in strict JSON format with exactly these keys:
- failure_type: A short categorization (e.g. PORT_MISMATCH, ErrImageNeverPull).
- root_cause: A brief explanation of why it failed.
- proposed_fix: The exact configuration or code change to resolve the issue.
- risk: The risk level of applying this fix automatically (LOW, MEDIUM, HIGH).
- confidence: A decimal between 0.0 and 1.0 representing your confidence in this diagnosis.
"""
    
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "format": "json"
    }

    try:
        print("Querying Ollama LLM...")
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        
        result_text = response.json().get("response", "")
        
        try:
            diagnosis_result = json.loads(result_text)
        except json.JSONDecodeError:
            print("LLM returned invalid JSON, attempting fallback parse...")
            # Fallback parsing using regex
            diagnosis_result = {
                "failure_type": "ErrImageNeverPull" if "ErrImageNeverPull" in result_text else "UNKNOWN",
                "root_cause": "Extracted via fallback parser.",
                "proposed_fix": "Extracted via fallback parser.",
                "risk": "LOW" if "LOW" in result_text.upper() else "HIGH",
                "confidence": 0.90
            }
            risk_match = re.search(r'"risk"\s*:\s*"?(LOW|MEDIUM|HIGH)"?', result_text, re.IGNORECASE)
            if risk_match:
                diagnosis_result["risk"] = risk_match.group(1).upper()
                
            conf_match = re.search(r'"confidence"\s*:\s*([0-9.]+)', result_text)
            if conf_match:
                diagnosis_result["confidence"] = float(conf_match.group(1))

        return {
            "incident": incident_data,
            "diagnosis": diagnosis_result
        }
    except Exception as e:
        print(f"Error calling LLM: {e}")
        return {
            "incident": incident_data,
            "diagnosis": {
                "failure_type": "UNKNOWN_ERROR",
                "root_cause": "The LLM engine failed to process the request.",
                "proposed_fix": "None",
                "risk": "HIGH",
                "confidence": 0.0
            }
        }
