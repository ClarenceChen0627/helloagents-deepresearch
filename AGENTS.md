# Repository Guidelines

## Project Structure & Module Organization

This repository contains a local deep-research assistant with a FastAPI backend and Vue frontend.

- `backend/src/`: Python application code. `main.py` exposes HTTP APIs, `agent.py` coordinates research workflows, and `services/` contains planning, search, summarization, reporting, and tool-event helpers.
- `backend/.env.example`: backend configuration template. Do not commit `backend/.env`.
- `frontend/src/`: Vue 3 application code. `App.vue` holds the main UI and `services/api.ts` wraps backend calls.
- `frontend/dist/`, `frontend/node_modules/`, `backend/notes/`, and `local-notes/` are local/generated and ignored.
- `docs/` is reserved for formal project documentation when added.

## Build, Test, and Development Commands

Backend:

```bash
cd backend
uv sync
uv run python src/main.py
```

Frontend:

```bash
cd frontend
npm install
npm run dev
npm run build
```

`npm run dev` starts Vite on port `5174`. `npm run build` runs TypeScript checking with `vue-tsc` and creates a production build.

## Coding Style & Naming Conventions

Use UTF-8 for all source and documentation files. Python targets 3.10+ and is configured for Ruff in `backend/pyproject.toml`; prefer type hints and small service modules. Use `snake_case` for Python functions and variables, and `PascalCase` for dataclasses/classes.

Frontend code uses Vue 3 with TypeScript. Use `camelCase` for variables/functions, `PascalCase` for component-like types, and keep API access in `frontend/src/services/api.ts`.

## Testing Guidelines

There is no committed test suite yet. Before pushing frontend changes, run:

```bash
cd frontend
npm run build
```

For backend changes, at minimum start the API and verify `GET /healthz`. If tests are added, place backend tests under `backend/tests/` and use names like `test_research_plan.py`.

## Commit & Pull Request Guidelines

Recent history uses short imperative commits, sometimes with Conventional Commit prefixes, for example `feat: implement history view and persistence`, `style(frontend): ...`, and `chore: ...`. Prefer that style.

Pull requests should include a concise summary, affected areas (`backend`, `frontend`, or docs), verification steps, linked issues when applicable, and screenshots or screen recordings for UI changes.

## Security & Configuration Tips

Keep API keys in `backend/.env` only. Do not commit generated notes, local drafts, `.env` files, dependency folders, or build outputs. Use `backend/.env.example` when documenting configuration changes.
