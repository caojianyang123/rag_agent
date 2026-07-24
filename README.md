# Enterprise QA System

企业级智能知识问答系统，基于 **LangChain 1.0+** 构建，集成 RAG 检索增强、多工具调用、MCP 协议、SSE 流式响应等核心能力，支持 Docker 全栈一键部署。

## 功能特性

- 🤖 **智能问答**：基于 LangChain `create_agent` 构建的智能体，支持多轮对话与上下文管理
- 📚 **RAG 知识库检索**：ChromaDB 向量检索，精准匹配企业文档（强制优先调用）
- 🔧 **多工具协同**：内置 4 个工具 + MCP 协议扩展 3 个工具，覆盖计算/搜索/数据分析/系统查询
- 🔌 **MCP 协议集成**：通过 `langchain-mcp-adapters` 以 stdio 方式挂载独立工具服务端
- 💬 **SSE 流式响应**：逐字流式输出，提升交互体验
- 🔐 **JWT 认证**：基于 bcrypt 密码加密 + JWT Token 的用户认证体系
- 📁 **文档管理**：支持 txt / md / pdf 上传，自动分块向量化入库
- 🐳 **Docker 全栈部署**：一条命令启动 MySQL + Ollama + 后端 + 前端（Nginx）

## 技术栈

### 后端
| 类别 | 技术 |
|------|------|
| Web 框架 | FastAPI + Uvicorn |
| 数据校验 | Pydantic v2 |
| AI 框架 | **LangChain 1.0+**（`create_agent`）|
| LLM | 通义千问 qwen3.7-max（DashScope）/ Ollama qwen2.5:1.5b（本地备用）|
| Embedding | text-embedding-v4（DashScope）|
| 向量数据库 | ChromaDB |
| 关系数据库 | MySQL 8.0 + SQLAlchemy 2.0 |
| 认证授权 | JWT + bcrypt |
| 工具协议 | MCP (Model Context Protocol) |

### 前端
| 类别 | 技术 |
|------|------|
| 框架 | React 18 + TypeScript |
| 构建 | Vite |
| 样式 | TailwindCSS 3 |
| 路由 | React Router v6 |
| 通知 | react-hot-toast |
| 图标 | Lucide React |

## 快速开始（Docker 一键部署，推荐）

### 环境要求
- Docker 20+ 与 Docker Compose

### 步骤

```bash
1. 克隆项目
git clone <your-repo-url> cd enterprise-qa-system</your-repo-url>

2. 创建 .env 文件（参考下方配置说明）
3. 一键构建并启动全部服务
docker-compose up -d --build

4. 查看服务状态
docker-compose ps

5. 访问应用
前端：http://localhost:3000
后端 API 文档：http://localhost:8000/docs

Plain Text


服务端口映射：

| 服务 | 容器端口 | 宿主机端口 | 说明 |
|------|---------|-----------|------|
| MySQL | 3306 | 3307 | 避开本机已有 MySQL |
| Ollama | 11434 | 11434 | 本地 LLM 服务 |
| Backend | 8000 | 8000 | FastAPI 后端 |
| Frontend | 80 | 3000 | Nginx 托管前端静态资源 |

> **首次启动 Ollama 后需拉取模型**：`docker exec enterprise-qa-ollama ollama pull qwen2.5:1.5b`

### 停止与清理

```bash
docker-compose down # 停止容器，保留数据 docker-compose down -v # 停止并清除所有数据卷


Plain Text


## 本地开发部署

若不使用 Docker，可分别启动各服务：

### 1. 启动依赖服务
```bash
仅启动 MySQL 和 Ollama
docker-compose up -d mysql ollama


Plain Text


### 2. 后端
```bash
安装依赖（建议用虚拟环境）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

初始化数据库
python scripts/init_db.py

启动后端
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload


Plain Text


### 3. 前端
```bash
cd frontend npm install npm run dev # 默认 http://localhost:5173


Plain Text


## 环境变量配置

在项目根目录创建 `.env` 文件：

```env
数据库配置
DATABASE_URL="mysql+mysqlconnector://root:root@localhost:3307/enterprise_qa"

阿里云百炼平台（从系统环境变量读取，勿提交到 git）
DASHSCOPE_API_KEY="your-api-key" DASHSCOPE_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1" LLM_MODEL="qwen3.7-max" EMBEDDING_MODEL="text-embedding-v4"

Ollama 本地模型（备用，DASHSCOPE_API_KEY 为空时启用）
OLLAMA_MODEL="qwen2.5:1.5b" OLLAMA_BASE_URL="http://localhost:11434"

向量库与文档路径
CHROMA_DB_PATH="./data/chroma" DOCS_PATH="./data/docs"

JWT 配置
JWT_SECRET_KEY="your-secret-key-change-in-production" JWT_ALGORITHM="HS256" JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

服务端口
PORT=8000


Plain Text


> ⚠️ **安全提示**：`DASHSCOPE_API_KEY` 与 `JWT_SECRET_KEY` 切勿硬编码到 `docker-compose.yml` 并提交 git，建议通过 `.env` 文件或系统环境变量注入。

## 项目结构
enterprise-qa-system/ ├── src/ # 后端源码 │ ├── agent/qa_agent.py # 智能体创建与 LLM 选择 │ ├── api/ │ │ ├── routes/ # 路由：auth / chat / documents / tools │ │ └── schemas.py # Pydantic 请求/响应模型 │ ├── config/settings.py # 配置管理（pydantic-settings） │ ├── database/ # SQLAlchemy 模型与 CRUD │ ├── rag/ # RAG 组件：文档加载、向量存储 │ ├── tools/ # 内置工具实现 │ ├── main.py # FastAPI 应用入口 │ └── mcp_server.py # MCP 工具服务端（独立进程） ├── frontend/ # 前端源码 │ ├── src/ │ │ ├── api/index.ts # API 请求封装 │ │ ├── components/ # Layout、Sidebar │ │ ├── contexts/AuthContext.tsx # 认证上下文 │ │ └── pages/ # LoginPage / ChatPage / DocumentsPage / ToolsPage │ ├── Dockerfile # 多阶段构建：node 编译 + nginx 托管 │ └── nginx.conf ├── scripts/ │ ├── init_db.py # 数据库表初始化 │ └── test_*.py # 各模块测试脚本 ├── data/ # 运行时数据（向量库 + 上传文档） ├── Dockerfile # 后端镜像 ├── docker-compose.yml # 全栈编排 ├── requirements.txt # Python 依赖 └── README.md


Plain Text


## 核心架构
用户 ──(JWT)──> Nginx(前端) ──> FastAPI 后端 │ ▼ LangChain Agent (create_agent) │ ┌──────────────┼──────────────┐ ▼ ▼ ▼ 内置工具(4个) MCP工具(3个) LLM 推理 ┌──────────┐ ┌──────────┐ ┌──────────┐ │knowledge │ │query_ │ │qwen3.7- │ │search │ │conversa- │ │max │ │calculator│ │tions │ │(DashScope│ │web_search│ │get_doc │ │ /Ollama) │ │analyze_ │ │stats │ └──────────┘ │csv │ │get_sys_ │ └──────────┘ │stats │ │ └──────────┘ ▼ │ ChromaDB MCP Server (向量检索) (stdio 子进程) │ │ └──────┬───────┘ ▼ MySQL 8.0 (用户/会话/消息/文档)


Plain Text


## API 接口

启动后端后访问 `http://localhost:8000/docs` 查看完整 Swagger 文档。

### 认证
| 接口 | 方法 | 说明 |
|------|------|------|
| `/auth/register` | POST | 用户注册 |
| `/auth/login` | POST | 用户登录，返回 JWT |

### 聊天
| 接口 | 方法 | 说明 |
|------|------|------|
| `/chat/stream` | POST | SSE 流式聊天 |
| `/chat/conversations` | GET | 获取用户会话列表 |
| `/chat/conversations/{id}` | GET | 获取指定会话消息 |
| `/chat/conversations/{id}` | DELETE | 删除会话 |

### 文档管理
| 接口 | 方法 | 说明 |
|------|------|------|
| `/documents/upload` | POST | 上传文档（txt/md/pdf）|
| `/documents/` | GET | 获取文档列表 |

### 工具管理
| 接口 | 方法 | 说明 |
|------|------|------|
| `/tools/` | GET | 获取工具列表 |
| `/tools/` | POST | 创建工具 |
| `/tools/{name}/status` | PUT | 启用/禁用工具 |
| `/tools/{name}` | DELETE | 删除工具 |

### 其他
| 接口 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 根路径 |
| `/health` | GET | 健康检查 |

## 工具列表

### 内置工具（4 个，src/tools/）

| 工具 | 文件 | 说明 |
|------|------|------|
| `knowledge_search` | knowledge_tool.py | 企业知识库向量检索（Agent 强制优先调用）|
| `calculator` | calculator_tool.py | 数学表达式计算 |
| `web_search` | search_tool.py | Bing 网络搜索 |
| `analyze_csv` | data_analysis_tool.py | CSV 文件数据分析 |

### MCP 扩展工具（3 个，src/mcp_server.py）

通过 `langchain-mcp-adapters` 以 stdio 方式独立进程运行，Agent 启动时自动加载。

| 工具 | 说明 |
|------|------|
| `query_conversations` | 搜索历史对话记录 |
| `get_document_stats` | 查询知识库文档统计 |
| `get_system_stats` | 查询系统整体状态（用户/会话/消息/文档数）|

## 数据库模型

| 表 | 说明 |
|----|------|
| `users` | 用户（username / email / hashed_password）|
| `conversations` | 会话（user_id / title）|
| `messages` | 消息（conversation_id / role / content）|
| `documents` | 文档（user_id / filename / file_path / chunk_count）|
| `tools` | 工具配置（name / description / tool_type / config / enabled）|

## 使用示例

### 1. 注册并登录
```bash
注册
curl -X POST http://localhost:8000/auth/register
-H "Content-Type: application/json"
-d '{"username":"testuser","email":"test@test.com","password":"test123"}'

登录获取 Token
curl -X POST http://localhost:8000/auth/login
-H "Content-Type: application/x-www-form-urlencoded"
-d "username=testuser&password=test123"


Plain Text


### 2. 上传知识库文档
```bash
curl -X POST http://localhost:8000/documents/upload
-H "Authorization: Bearer YOUR_TOKEN"
-F "file=@/path/to/doc.txt"


Plain Text


### 3. 流式问答
```bash
curl -X POST http://localhost:8000/chat/stream
-H "Authorization: Bearer YOUR_TOKEN"
-H "Content-Type: application/json"
-d '{"query":"介绍一下公司的新产品","chat_history":[]}'


Plain Text


## 许可证

MIT License
