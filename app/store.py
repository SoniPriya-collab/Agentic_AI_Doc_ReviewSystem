from __future__ import annotations
import uuid

_store: dict[str, dict] = {}


def create_task(raw_input: str) -> tuple[str, dict]:
    task_id = str(uuid.uuid4())
    state = {
        "raw_input": raw_input,
        "draft": "",
        "critic_output": None,
        "revision_count": 0,
        "awaiting_human": False,
        "human_approved": None,
        "final_document": "",
        "error": ""
    }
    _store[task_id] = state
    return task_id, state


def get_task(task_id: str) -> dict | None:
    return _store.get(task_id)


def update_task(task_id: str, state: dict) -> None:
    _store[task_id] = dict(state)