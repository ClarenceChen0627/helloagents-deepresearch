"""FastAPI entrypoint exposing the DeepResearchAgent via HTTP."""

from __future__ import annotations

import json
import sys
from typing import Any, Dict, Iterator, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from loguru import logger
from pydantic import BaseModel, Field

from config import Configuration, SearchAPI
from agent import DeepResearchAgent
from models import TodoItem

# 添加控制台日志处理程序
logger.add(
    sys.stderr,
    level="INFO",
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <4}</level> | <cyan>using_function:{function}</cyan> | <cyan>{file}:{line}</cyan> | <level>{message}</level>",
    colorize=True,
)


# 添加错误日志文件处理程序
logger.add(
    sink=sys.stderr,
    level="ERROR",
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <4}</level> | <cyan>using_function:{function}</cyan> | <cyan>{file}:{line}</cyan> | <level>{message}</level>",
    colorize=True,
)


class ResearchRequest(BaseModel):
    """Payload for triggering a research run."""

    topic: str = Field(..., description="Research topic supplied by the user")
    search_api: SearchAPI | None = Field(
        default=None,
        description="Override the default search backend configured via env",
    )


class PlannedTaskPayload(BaseModel):
    """Editable research plan item submitted by the client."""

    title: str = Field(..., description="Short task title")
    intent: str = Field(default="", description="What the task should answer")
    query: str = Field(default="", description="Search query used during execution")


class ResearchExecuteRequest(ResearchRequest):
    """Payload for executing a confirmed plan."""

    todo_items: list[PlannedTaskPayload] = Field(
        default_factory=list,
        description="Optional confirmed task plan supplied by the user",
    )


class ResearchResponse(BaseModel):
    """HTTP response containing the generated report and structured tasks."""

    report_markdown: str = Field(
        ..., description="Markdown-formatted research report including sections"
    )
    todo_items: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Structured TODO items with summaries and sources",
    )


class ResearchPlanResponse(BaseModel):
    """HTTP response containing an editable plan draft."""

    topic: str = Field(..., description="Research topic supplied by the user")
    todo_items: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Structured TODO items ready for user review and editing",
    )


def _mask_secret(value: Optional[str], visible: int = 4) -> str:
    """Mask sensitive tokens while keeping leading and trailing characters."""
    if not value:
        return "unset"

    if len(value) <= visible * 2:
        return "*" * len(value)

    return f"{value[:visible]}...{value[-visible:]}"


def _build_config(payload: ResearchRequest) -> Configuration:
    overrides: Dict[str, Any] = {}

    if payload.search_api is not None:
        overrides["search_api"] = payload.search_api

    return Configuration.from_env(overrides=overrides)


def _serialize_todo_item(item: TodoItem) -> dict[str, Any]:
    return {
        "id": item.id,
        "title": item.title,
        "intent": item.intent,
        "query": item.query,
        "status": item.status,
        "summary": item.summary,
        "sources_summary": item.sources_summary,
        "note_id": item.note_id,
        "note_path": item.note_path,
    }


def _to_todo_items(
    payload_items: list[PlannedTaskPayload],
    topic: str,
) -> list[TodoItem]:
    todo_items: list[TodoItem] = []

    for index, item in enumerate(payload_items, start=1):
        title = item.title.strip() or f"Task {index}"
        intent = item.intent.strip() or "Explore a key angle of the research topic"
        query = item.query.strip() or topic

        todo_items.append(
            TodoItem(
                id=index,
                title=title,
                intent=intent,
                query=query,
            )
        )

    return todo_items


def create_app() -> FastAPI:
    app = FastAPI(title="HelloAgents Deep Researcher")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def log_startup_configuration() -> None:
        config = Configuration.from_env()

        if config.llm_provider == "ollama":
            base_url = config.sanitized_ollama_url()
        elif config.llm_provider == "lmstudio":
            base_url = config.lmstudio_base_url
        else:
            base_url = config.llm_base_url or "unset"

        logger.info(
            "DeepResearch configuration loaded: provider=%s model=%s base_url=%s search_api=%s "
            "max_loops=%s fetch_full_page=%s tool_calling=%s strip_thinking=%s api_key=%s",
            config.llm_provider,
            config.resolved_model() or "unset",
            base_url,
            (config.search_api.value if isinstance(config.search_api, SearchAPI) else config.search_api),
            config.max_web_research_loops,
            config.fetch_full_page,
            config.use_tool_calling,
            config.strip_thinking_tokens,
            _mask_secret(config.llm_api_key),
        )

    @app.get("/healthz")
    def health_check() -> Dict[str, str]:
        return {"status": "ok"}

    @app.post("/research/plan", response_model=ResearchPlanResponse)
    def plan_research(payload: ResearchRequest) -> ResearchPlanResponse:
        try:
            config = _build_config(payload)
            agent = DeepResearchAgent(config=config)
            todo_items = agent.plan(payload.topic)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except Exception as exc:  # pragma: no cover - defensive guardrail
            raise HTTPException(status_code=500, detail="Research planning failed") from exc

        return ResearchPlanResponse(
            topic=payload.topic,
            todo_items=[_serialize_todo_item(item) for item in todo_items],
        )

    @app.post("/research", response_model=ResearchResponse)
    def run_research(payload: ResearchExecuteRequest) -> ResearchResponse:
        try:
            config = _build_config(payload)
            agent = DeepResearchAgent(config=config)
            confirmed_plan = _to_todo_items(payload.todo_items, payload.topic)
            result = agent.run(
                payload.topic,
                todo_items=confirmed_plan if confirmed_plan else None,
            )
        except ValueError as exc:  # Likely due to unsupported configuration
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except Exception as exc:  # pragma: no cover - defensive guardrail
            raise HTTPException(status_code=500, detail="Research failed") from exc

        return ResearchResponse(
            report_markdown=(result.report_markdown or result.running_summary or ""),
            todo_items=[_serialize_todo_item(item) for item in result.todo_items],
        )

    @app.post("/research/stream")
    def stream_research(payload: ResearchExecuteRequest) -> StreamingResponse:
        try:
            config = _build_config(payload)
            agent = DeepResearchAgent(config=config)
            confirmed_plan = _to_todo_items(payload.todo_items, payload.topic)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        def event_iterator() -> Iterator[str]:
            try:
                for event in agent.run_stream(
                    payload.topic,
                    todo_items=confirmed_plan if confirmed_plan else None,
                ):
                    yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
            except Exception as exc:  # pragma: no cover - defensive guardrail
                logger.exception("Streaming research failed")
                error_payload = {"type": "error", "detail": str(exc)}
                yield f"data: {json.dumps(error_payload, ensure_ascii=False)}\n\n"

        return StreamingResponse(
            event_iterator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            },
        )

    @app.get("/history")
    def get_history_list() -> dict[str, Any]:
        """Fetch the list of historical research sessions."""
        config = Configuration.from_env()
        if not config.notes_workspace:
            return {"history": []}
            
        import json
        from pathlib import Path
        index_path = Path(config.notes_workspace) / "notes_index.json"
        
        if not index_path.exists():
            return {"history": []}
            
        try:
            with open(index_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                
            history_list = []
            for note in data.get("notes", []):
                if note.get("type") == "conclusion":
                    history_list.append({
                        "id": note.get("id"),
                        "title": note.get("title", "").replace("研究报告：", "").strip(),
                        "created_at": note.get("created_at")
                    })
            
            # Sort by creation time descending
            history_list.sort(key=lambda x: x.get("created_at", ""), reverse=True)
            return {"history": history_list}
        except Exception as exc:
            logger.error("Failed to read history index: %s", exc)
            raise HTTPException(status_code=500, detail="Failed to read history")
            
    @app.get("/history/{note_id}")
    def get_history_detail(note_id: str) -> dict[str, Any]:
        """Fetch the full details of a specific historical research session."""
        config = Configuration.from_env()
        if not config.notes_workspace:
            raise HTTPException(status_code=404, detail="Notes workspace not configured")
            
        import json
        from pathlib import Path
        workspace = Path(config.notes_workspace)
        
        # Try to load the full structured history first
        history_path = workspace / f"history_{note_id}.json"
        if history_path.exists():
            try:
                with open(history_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as exc:
                logger.error("Failed to read history file %s: %s", history_path, exc)
                
        # Graceful degradation: If rich history json doesn't exist, read the markdown report
        # and try to reconstruct the todo_items from adjacent task_state notes in the index.
        report_path = workspace / f"{note_id}.md"
        report_markdown = ""
        if report_path.exists():
            with open(report_path, "r", encoding="utf-8") as f:
                report_markdown = f.read()
                
        # Reconstruct todo_items from notes_index.json
        todo_items = []
        topic = "历史研究日志"
        try:
            index_path = workspace / "notes_index.json"
            if index_path.exists():
                with open(index_path, "r", encoding="utf-8") as f:
                    index_data = json.load(f)
                
                notes_list = index_data.get("notes", [])
                
                # Find the index of this conclusion note
                target_idx = -1
                for i, note in enumerate(notes_list):
                    if note.get("id") == note_id:
                        target_idx = i
                        topic = note.get("title", "历史研究记录").replace("研究报告：", "").strip()
                        break
                        
                if target_idx != -1:
                    # Look backwards for task_state notes
                    for i in range(target_idx - 1, -1, -1):
                        prev_note = notes_list[i]
                        if prev_note.get("type") == "conclusion":
                            break # Reached previous session
                        if prev_note.get("type") == "task_state":
                            t_id = prev_note.get("id")
                            t_title = prev_note.get("title", "")
                            t_path = workspace / f"{t_id}.md"
                            t_content = ""
                            if t_path.exists():
                                with open(t_path, "r", encoding="utf-8") as f:
                                    # Skip frontmatter
                                    lines = f.readlines()
                                    start = 0
                                    if len(lines) > 0 and lines[0].strip() == "---":
                                        start = 1
                                        while start < len(lines) and lines[start].strip() != "---":
                                            start += 1
                                        start += 1
                                    t_content = "".join(lines[start:]).strip()
                                
                            todo_items.insert(0, {
                                "id": len(todo_items) + 1,
                                "title": t_title,
                                "status": "completed",
                                "summary": t_content,
                                "note_id": t_id,
                                "note_path": str(t_path)
                            })
        except Exception as e:
            logger.error("Failed to reconstruct legacy history: %s", e)

        import re
        if report_markdown:
            report_markdown = re.sub(r"^---[\s\S]+?---\n+", "", report_markdown).strip()

        return {
            "topic": topic,
            "report_markdown": report_markdown,
            "todo_items": todo_items,
            "tool_calls": []
        }

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
