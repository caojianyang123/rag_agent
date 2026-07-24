import requests

BASE = "http://localhost:8000"

# Login
r = requests.post(f"{BASE}/auth/login", data={"username": "cjy", "password": "123456"})
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# List conversations before delete
r = requests.get(f"{BASE}/chat/conversations", headers=headers)
print(f"Before: {[c['id'] for c in r.json()]}")

# Delete conversation 1
r = requests.delete(f"{BASE}/chat/conversations/1", headers=headers)
print(f"Delete conv1: {r.status_code} {r.text}")

# List conversations after delete
r = requests.get(f"{BASE}/chat/conversations", headers=headers)
print(f"After: {[c['id'] for c in r.json()]}")

# Try deleting non-existent conversation
r = requests.delete(f"{BASE}/chat/conversations/999", headers=headers)
print(f"Delete conv999: {r.status_code} {r.text}")
