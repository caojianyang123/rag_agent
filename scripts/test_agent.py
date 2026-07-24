import os, subprocess

result = subprocess.run(
    ["powershell", "-Command", "[System.Environment]::GetEnvironmentVariable('DASHSCOPE_API_KEY', 'User')"],
    capture_output=True, text=True
)
os.environ["DASHSCOPE_API_KEY"] = result.stdout.strip()

import sys
sys.path.insert(0, "D:\\杭州简历项目\\enterprise-qa-system")

from src.tools import DEFAULT_TOOLS
print("=== Registered Tools ===")
for t in DEFAULT_TOOLS:
    print(f"  - {t.name}: {t.description[:60]}...")

from src.agent.qa_agent import create_qa_agent
agent = create_qa_agent()
print(f"\n=== Agent created successfully ===")
print(f"Agent type: {type(agent).__name__}")
