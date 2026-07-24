import os
import subprocess

result = subprocess.run(
    ["powershell", "-Command", "[System.Environment]::GetEnvironmentVariable('DASHSCOPE_API_KEY', 'User')"],
    capture_output=True, text=True
)
key = result.stdout.strip()
print(f"API Key: {key[:10]}...")
os.environ["DASHSCOPE_API_KEY"] = key

from langchain_openai import OpenAIEmbeddings

embeddings = OpenAIEmbeddings(
    model="text-embedding-v4",
    api_key=key,
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    check_embedding_ctx_length=False,
)
try:
    result = embeddings.embed_documents(["hello world", "test document"])
    print(f"embed_documents OK, dim: {len(result[0])}")
except Exception as e:
    print(f"embed_documents Error: {e}")

try:
    result = embeddings.embed_query("hello world")
    print(f"embed_query OK, dim: {len(result)}")
except Exception as e:
    print(f"embed_query Error: {e}")
