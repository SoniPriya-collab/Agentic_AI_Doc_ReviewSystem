from unittest.mock import MagicMock, patch
import json
import pytest

from app.models import AgentState, CriticOutput
from agents.graph import route_after_critic, critic_node, writer_node


def make_state(**kwargs) -> AgentState:
    return AgentState(raw_input="Build a login page.", **kwargs)


# Routing tests

def test_approved_goes_to_human():
    state = make_state(
        critic_output=CriticOutput(scores={}, total=9,
                                   status="approved", feedback=[])
    )
    assert route_after_critic(state) == "human_pause_node"


def test_low_score_goes_to_writer():
    state = make_state(
        revision_count=0,
        critic_output=CriticOutput(scores={}, total=4,
                                   status="needs_revision",
                                   feedback=["Missing metrics."])
    )
    assert route_after_critic(state) == "writer_node"
    assert state.revision_count == 1


def test_max_revisions_goes_to_human():
    state = make_state(
        revision_count=3,
        critic_output=CriticOutput(scores={}, total=3,
                                   status="needs_revision",
                                   feedback=["Still broken."])
    )
    assert route_after_critic(state) == "human_pause_node"


# Critic tests

@patch("agents.graph.get_llm")
def test_critic_parses_clean_json(mock_get_llm):
    payload = {"scores": {"executive_summary": 2, "problem_statement": 2,
                          "success_metrics": 2, "user_personas": 2,
                          "functional_reqs": 2},
               "total": 10, "status": "approved", "feedback": []}
    mock_get_llm.return_value.invoke.return_value = MagicMock(
        content=json.dumps(payload))
    result = critic_node(make_state(draft="# Doc"))
    assert result.critic_output.total == 10


@patch("agents.graph.get_llm")
def test_critic_handles_fenced_json(mock_get_llm):
    payload = {"scores": {}, "total": 5,
               "status": "needs_revision", "feedback": ["Missing metrics."]}
    mock_get_llm.return_value.invoke.return_value = MagicMock(
        content=f"```json\n{json.dumps(payload)}\n```")
    result = critic_node(make_state(draft="# Doc"))
    assert result.critic_output.status == "needs_revision"


@patch("agents.graph.get_llm")
def test_critic_handles_bad_json(mock_get_llm):
    mock_get_llm.return_value.invoke.return_value = MagicMock(
        content="not json")
    result = critic_node(make_state(draft="# Doc"))
    assert result.critic_output.status == "needs_revision"
    assert result.critic_output.total == 0