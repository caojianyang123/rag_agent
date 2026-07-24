import os, subprocess, sys

result = subprocess.run(
    ["powershell", "-Command", "[System.Environment]::GetEnvironmentVariable('DASHSCOPE_API_KEY', 'User')"],
    capture_output=True, text=True
)
os.environ["DASHSCOPE_API_KEY"] = result.stdout.strip()
sys.path.insert(0, "D:\\杭州简历项目\\enterprise-qa-system")

from src.agent.qa_agent import create_qa_agent, generate_response

agent = create_qa_agent()
query = "你这里都有哪些鞋子产品"
print(f"Query: {query}\n")

response = generate_response(agent, query)
print(f"Response: {response[:500]}")
