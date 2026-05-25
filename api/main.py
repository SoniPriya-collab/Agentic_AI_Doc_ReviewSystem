from __future__ import annotations
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from agents.graph import build_graph
from app.models import (
    GenerateRequest,
    GenerateResponse,
    HumanApprovalRequest,
    CriticOutput,
)
from app.store import create_task, get_task, update_task

graph = build_graph()


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Agent system started.")
    yield


app = FastAPI(
    title="Agentic Document Review System",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _run_graph(task_id: str, state: dict) -> None:
    try:
        print(f"[{task_id[:8]}] Starting pipeline...")
        result = graph.invoke(state)
        update_task(task_id, result)
        print(f"[{task_id[:8]}] Pipeline complete!")
    except Exception as exc:
        print(f"[{task_id[:8]}] Error: {exc}")
        state["error"] = str(exc)
        update_task(task_id, state)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
def generate_document(body: GenerateRequest):
    task_id, state = create_task(body.raw_input)
    thread = threading.Thread(
        target=_run_graph,
        args=(task_id, state),
        daemon=True
    )
    thread.start()
    print(f"[{task_id[:8]}] Thread started.")
    return GenerateResponse(task_id=task_id, status="pending")


@app.get("/status/{task_id}", response_model=GenerateResponse)
def get_status(task_id: str):
    state = get_task(task_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Task not found.")

    if state.get("error"):
        status = "error"
    elif state.get("final_document"):
        status = "approved"
    elif state.get("awaiting_human"):
        status = "awaiting_human"
    else:
        status = "pending"

    critic = state.get("critic_output")
    critic_obj = CriticOutput(**critic) if critic else None

    return GenerateResponse(
        task_id=task_id,
        status=status,
        draft=state.get("draft", ""),
        critic_output=critic_obj,
        final_document=state.get("final_document", ""),
        revision_count=state.get("revision_count", 0),
        error=state.get("error", ""),
    )


@app.post("/approve/{task_id}", response_model=GenerateResponse)
def human_approve(task_id: str, body: HumanApprovalRequest):
    state = get_task(task_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Task not found.")
    if not state.get("awaiting_human"):
        raise HTTPException(
            status_code=400,
            detail="Task not awaiting approval."
        )

    state["human_approved"] = body.approved
    state["awaiting_human"] = False

    if body.approved:
        state["final_document"] = state["draft"]
    else:
        state["error"] = f"Rejected: {body.comment or 'none'}"

    update_task(task_id, state)

    critic = state.get("critic_output")
    critic_obj = CriticOutput(**critic) if critic else None

    return GenerateResponse(
        task_id=task_id,
        status="approved" if body.approved else "error",
        draft=state.get("draft", ""),
        critic_output=critic_obj,
        final_document=state.get("final_document", ""),
        revision_count=state.get("revision_count", 0),
        error=state.get("error", ""),
    )