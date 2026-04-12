import requests

response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "qwen2.5-coder:1.5b",
        "prompt": "Write SQL to get all users",
        "stream": False
    }
)

print(response.json()["response"])