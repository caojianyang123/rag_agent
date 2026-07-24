"""Quick test to reproduce the tool error."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set API key
os.environ["DASHSCOPE_API_KEY"] = os.environ.get("DASHSCOPE_API_KEY") or "sk-184f9ce6994d4358967d8dc4746c5016"

from src.agent.qa_agent import create_qa_agent, generate_response

print("Creating agent...")
agent = create_qa_agent()
print("Agent created successfully")

# Check tools
from src.tools import DEFAULT_TOOLS
for t in DEFAULT_TOOLS:
    print(f"  Tool: {t.name}, args: {t.args_schema.schema() if hasattr(t.args_schema, 'schema') else t.args_schema}")

print("\nTesting query...")
try:
    result = generate_response(agent, "我上传过什么文档")
    print(f"Result: {result[:500]}")
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
