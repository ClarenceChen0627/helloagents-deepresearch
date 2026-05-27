# HelloAgents Deep Research

一个面向本地部署的深度研究助手。它结合后端研究编排、网页检索、任务拆解、流式执行和 Markdown 报告预览，支持在浏览器里完成研究计划生成、编辑和执行。

## 功能

- 生成研究计划，并允许在执行前手动编辑任务
- 流式展示研究进度、任务状态和工具调用
- 生成 Markdown 格式的研究报告
- 查看历史研究记录
- 支持多种检索源和 LLM 配置

## 技术栈

- 后端：Python、FastAPI、HelloAgents、Uvicorn
- 前端：Vue 3、Vite、TypeScript、Marked、DOMPurify
- 存储：本地 notes 工作区

## 目录结构

```text
.
├─ backend/        后端服务
├─ frontend/       前端界面
├─ docs/           正式文档
├─ local-notes/    本地沉淀资料，不上传 GitHub
└─ README.md
```

## 环境要求

- Python 3.10+
- Node.js 18+
- 一个可用的 LLM 服务或兼容 API

## 本地启动

### 1. 启动后端

```bash
cd backend
uv sync
cp .env.example .env
uv run python src/main.py
```

后端默认运行在 `http://localhost:8000`

### 2. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端默认运行在 `http://localhost:5174`

## 环境变量

后端主要配置见 `backend/.env.example`，常用项包括：

- `SEARCH_API`
- `LLM_PROVIDER`
- `LLM_MODEL_ID`
- `LLM_API_KEY`
- `LLM_BASE_URL`
- `NOTES_WORKSPACE`

前端可选配置：

- `VITE_API_BASE_URL`

## API 概览

- `GET /healthz`
- `POST /research/plan`
- `POST /research`
- `POST /research/stream`
- `GET /history`
- `GET /history/{note_id}`

更多后端细节见 [backend/README.md](../backend/README.md)。
