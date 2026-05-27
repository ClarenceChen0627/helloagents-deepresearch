# helloagents-deepresearch-backend

Backend service for the HelloAgents Deep Research application.

[中文版说明](../docs/backend/README-zh.md)

## Responsibilities

- Expose FastAPI endpoints for research planning and execution
- Orchestrate HelloAgents-based research workflows
- Stream task progress and tool events to the frontend
- Persist generated notes and historical research records locally

## Setup

```bash
cd backend
uv sync
cp .env.example .env
```

Edit `.env` and configure at least:

- `LLM_PROVIDER`
- `LLM_MODEL_ID`
- `LLM_API_KEY`
- `LLM_BASE_URL`
- `SEARCH_API`

## Run

Recommended:

```bash
uv run python src/main.py
```

Alternative:

```bash
python src/main.py
```

The backend runs at `http://localhost:8000` by default.

## API

- `GET /healthz`
- `POST /research/plan`
- `POST /research`
- `POST /research/stream`
- `GET /history`
- `GET /history/{note_id}`

## Frontend

Start the frontend in a separate terminal:

```bash
cd ../frontend
npm install
npm run dev
```

Open `http://localhost:5174`.
