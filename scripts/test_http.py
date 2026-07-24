"""Test chat via HTTP API."""
import requests

# Login
r = requests.post("http://localhost:8000/auth/login", data={"username": "cjy", "password": "123456"})
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Test chat - ask about documents
r2 = requests.post("http://localhost:8000/chat/stream", json={"query": "我上传过什么文档"}, headers=headers)
print(f"Status: {r2.status_code}")
for line in r2.text.split("\n"):
    if line.startswith("data: "):
        print(line[6:], end="")
print()
