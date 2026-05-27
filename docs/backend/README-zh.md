# helloagents-deepresearch-backend

HelloAgents Deep Research 的后端服务，用于研究计划生成、任务执行、流式进度推送和历史记录读取。

## 职责

- 提供研究计划和研究执行相关的 FastAPI 接口
- 编排基于 HelloAgents 的深度研究流程
- 向前端流式返回任务进度和工具调用事件
- 将生成的笔记和历史研究记录保存在本地

## 安装

```bash
cd backend
uv sync
cp .env.example .env
```

编辑 `.env`，至少配置：

- `LLM_PROVIDER`
- `LLM_MODEL_ID`
- `LLM_API_KEY`
- `LLM_BASE_URL`
- `SEARCH_API`

## 启动

推荐方式：

```bash
uv run python src/main.py
```

也可以直接使用 Python：

```bash
python src/main.py
```

后端默认运行在 `http://localhost:8000`。

## API

- `GET /healthz`
- `POST /research/plan`
- `POST /research`
- `POST /research/stream`
- `GET /history`
- `GET /history/{note_id}`

## 启动前端

打开一个新的终端窗口：

```bash
cd frontend
npm install
npm run dev
```

然后访问 `http://localhost:5174`。
