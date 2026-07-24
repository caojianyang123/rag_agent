"""Test MCP tools via HTTP chat."""
import requests

r = requests.post("http://localhost:8000/auth/login", data={"username": "cjy", "password": "123456"})
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Test MCP tool: get_system_stats
print("=== Test: system stats ===")
r2 = requests.post("http://localhost:8000/chat/stream", json={"query": "系统现在有多少用户和对话"}, headers=headers)
for line in r2.text.split("\n"):
    if line.startswith("data: "):
        print(line[6:], end="")
print("\n")

# Test MCP tool: query_conversations
print("=== Test: query conversations ===")
r3 = requests.post("http://localhost:8000/chat/stream", json={"query": "帮我查一下历史对话记录"}, headers=headers)
for line in r3.text.split("\n"):
    if line.startswith("data: "):
        print(line[6:], end="")
print()
