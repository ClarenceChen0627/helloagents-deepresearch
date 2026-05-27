# HelloAgents Deep Research

HelloAgents Deep Research is a locally deployable deep-research assistant. It combines backend research orchestration, web search, editable task planning, streaming execution, and Markdown report preview in a browser-based workflow.

[中文版说明](docs/README-zh.md)

## Features

- Generate a research plan before execution
- Edit, reorder, add, and remove planned research tasks
- Stream research progress, task status, and tool events
- Render final reports and task summaries as Markdown
- Browse historical research sessions
- Configure different search backends and LLM providers

## Tech Stack

- Backend: Python, FastAPI, HelloAgents, Uvicorn
- Frontend: Vue 3, Vite, TypeScript, Marked, DOMPurify
- Storage: local notes workspace

## Project Structure

```txt
.
├─ backend/        Backend service
├─ frontend/       Frontend application
├─ docs/           Project documentation
├─ local-notes/    Local-only notes and drafts
└─ README.md
```

## Requirements

- Python 3.10+
- Node.js 18+
- A usable LLM service or compatible API

## Local Development

### 1. Start the backend

```bash
cd backend
uv sync
cp .env.example .env
uv run python src/main.py
```

The backend runs at `http://localhost:8000` by default.

### 2. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:5174` by default.

## Configuration

Backend configuration lives in `backend/.env.example`. Common variables include:

- `SEARCH_API`
- `LLM_PROVIDER`
- `LLM_MODEL_ID`
- `LLM_API_KEY`
- `LLM_BASE_URL`
- `NOTES_WORKSPACE`

Optional frontend variable:

- `VITE_API_BASE_URL`

## API Overview

- `GET /healthz`
- `POST /research/plan`
- `POST /research`
- `POST /research/stream`
- `GET /history`
- `GET /history/{note_id}`

See [backend/README.md](backend/README.md) for backend-specific notes.
