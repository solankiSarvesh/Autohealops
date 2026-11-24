import requests

url = "http://localhost:11434/api/generate"
payload = {
    "model": "qwen2.5:7b",
    "prompt": "Say hello in valid JSON format: {\"message\": \"hello\"}",
    "stream": False,
    "format": "json"
}

try:
    response = requests.post(url, json=payload, timeout=300)
    print("JSON format ON:")
    print(response.json())
except Exception as e:
    print(e)

payload["format"] = ""
try:
    response = requests.post(url, json=payload, timeout=300)
    print("JSON format OFF:")
    print(response.json())
except Exception as e:
    print(e)
