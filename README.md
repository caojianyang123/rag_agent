# Enterprise QA System

企业级智能知识问答系统，基于 LangChain 1.0+ 构建，集成 RAG 检索增强、多工具调用、SSE 流式响应等核心能力。

## 功能特性

- 🤖 **智能问答**：基于大模型的智能问答引擎，支持多轮对话
- 📚 **知识库检索**：RAG 检索增强，精准匹配企业文档
- 🔍 **网络搜索**：集成 Bing 搜索，获取实时信息
- 🧮 **计算器**：数学计算能力
- 📊 **数据分析**：CSV 文件数据分析
- 💬 **流式响应**：SSE 流式输出，逐字显示
- 🔐 **用户认证**：JWT Token 认证机制
- 📁 **文档管理**：支持多格式文件上传与管理

## 技术栈

### 后端
- **框架**: FastAPI + Uvicorn
- **数据校验**: Pydantic v2
- **数据库**: MySQL + SQLAlchemy 2.0
- **向量数据库**: ChromaDB
- **认证授权**: JWT + bcrypt
- **AI 框架**: LangChain 0.2
- **LLM 集成**: 通义千问（DashScope API）/ Ollama
- **工具协议**: MCP (Model Context Protocol)

### 前端
- **框架**: React 18 + TypeScript
- **构建工具**: Vite
- **样式框架**: TailwindCSS 3
- **UI 组件**: Lucide React

## 快速开始

### 环境要求

- Python 3.11+
- Node.js 18+
- MySQL 8.0+
- Docker（可选，用于启动 MySQL 和 Ollama）

### 1. 启动依赖服务

```bash
# 使用 Docker 启动 MySQL 和 Ollama
docker-compose up -d
```

### 2. 后端配置

```bash
# 安装依赖
poetry install

# 或使用 pip
pip install -e .

# 初始化数据库
python scripts/init_db.py

# 启动后端服务
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. 前端配置

```bash
cd frontend
npm install
npm run dev
```

### 4. 环境变量

创建 `.env` 文件（参考 `.env`）：

```env
# 数据库配置
DATABASE_URL="mysql+mysqlconnector://root:root@localhost:3306/enterprise_qa"

# 阿里云百炼平台 API
DASHSCOPE_API_KEY="your-api-key"
DASHSCOPE_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
LLM_MODEL="qwen3.7-max"
EMBEDDING_MODEL="text-embedding-v4"

# JWT 配置
JWT_SECRET_KEY="your-secret-key"
JWT_ALGORITHM="HS256"
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30

# 服务端口
PORT=8000
```

> **注意**: `DASHSCOPE_API_KEY` 建议从系统环境变量读取，不要写在 `.env` 文件中。

## 项目结构

```
enterprise-qa-system/
├── src/                    # 后端源码
│   ├── agent/              # Agent 核心逻辑
│   ├── api/routes/         # API 路由
│   ├── config/             # 配置管理
│   ├── database/           # 数据库模型与操作
│   ├── rag/                # RAG 检索组件
│   ├── tools/              # 工具实现
│   ├── main.py             # 应用入口
│   └── mcp_server.py       # MCP 服务端
├── frontend/               # 前端源码
│   ├── src/
│   │   ├── components/     # UI 组件
│   │   ├── pages/          # 页面
│   │   ├── services/       # API 服务
│   │   └── types/          # 类型定义
│   ├── index.html
│   └── package.json
├── scripts/                # 脚本
│   └── init_db.py          # 数据库初始化
├── docker-compose.yml      # Docker 配置
├── pyproject.toml          # Python 依赖配置
└── README.md               # 项目说明
```

## API 文档

启动后端服务后，访问以下地址查看 API 文档：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 核心 API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/auth/register` | POST | 用户注册 |
| `/auth/login` | POST | 用户登录 |
| `/chat/stream` | POST | 流式聊天 |
| `/documents/upload` | POST | 上传文档 |
| `/documents/list` | GET | 获取文档列表 |
| `/health` | GET | 健康检查 |

## 使用示例

### 1. 用户注册

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "test123"}'
```

### 2. 用户登录

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=test123"
```

### 3. 流式聊天

```bash
curl -X POST http://localhost:8000/chat/stream \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "你好", "chat_history": []}'
```

## 工具列表

| 工具名称 | 类型 | 描述 |
|----------|------|------|
| `calculator` | 计算器 | 数学计算 |
| `web_search` | 搜索 | 网络搜索 |
| `analyze_csv` | 数据分析 | CSV 文件分析 |
| `knowledge_search` | 知识库检索 | 检索企业文档 |

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！