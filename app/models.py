from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, Field


class CriticOutput(BaseModel):
    scores: dict[str, int]
    total: int
    status: str           # "approved" or "needs_revision"
    feedback: list[str]


class AgentState(BaseModel):
    raw_input: str
    draft: str = ""
    critic_output: Optional[CriticOutput] = None
    revision_count: int = 0
    awaiting_human: bool = False
    human_approved: Optional[bool] = None
    final_document: str = ""
    error: str = ""


class GenerateRequest(BaseModel):
    raw_input: str = Field(..., min_length=10)


class GenerateResponse(BaseModel):
    task_id: str
    status: str
    draft: str = ""
    critic_output: Optional[CriticOutput] = None
    final_document: str = ""
    revision_count: int = 0
    error: str = ""


class HumanApprovalRequest(BaseModel):
    approved: bool
    comment: str = ""