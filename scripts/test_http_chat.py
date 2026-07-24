import requests
import json

BASE = "http://localhost:8000"

# Login first
login_resp = requests.post(f"{BASE}/auth/login", data={"username": "cjy", "password": "123456"})
print(f"Login: {login_resp.status_code}")
token = login_resp.json().get("access_token")
if not token:
    print(f"Login failed: {login_resp.text}")
    exit(1)

headers = {"Authorization": f"Bearer {token}"}

# Test chat
print("\n=== Testing chat with knowledge_search ===")
chat_resp = requests.post(
    f"{BASE}/chat/stream",
    json={"query": "你这里都有哪些鞋子产品", "chat_history": []},
    headers=headers,
    stream=True,
)
print(f"Chat status: {chat_resp.status_code}")
full_response = ""
for line in chat_resp.iter_lines(decode_unicode=True):
    if line and line.startswith("data: "):
        data = line[6:]
        if data == "[DONE]":
            break
        full_response += data

print(f"\nResponse: {full_response[:500]}")
