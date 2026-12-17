import json
from types import SimpleNamespace as NS
from unittest.mock import MagicMock

import pytest
from openai import APIConnectionError

from src import ai_tools
from src.ai_assistant import AssistantError, ask, create_client
from src.cost_tracker import CostTracker, calculate_cost
from src.rag_engine import Retriever
from src.student_analyzer import load_students

df = load_students()
retriever = Retriever([{"source": "g.txt", "text": "The passing grade is 60."}])


def reply(content=None, calls=None):
    message = NS(content=content, tool_calls=calls, model_dump=lambda **_: {"role": "assistant"})
    return NS(choices=[NS(message=message)], usage=NS(prompt_tokens=100, completion_tokens=20))


@pytest.mark.parametrize("bad", ["S999", "abc", "", None])
def test_invalid_id(bad):
    """Invalid or missing IDs return an error"""
    assert "error" in ai_tools.calculate_student_average(bad, df)


def test_status_tool():
    """S004 is reported as failing"""
    assert ai_tools.check_passing_status("s004", df)["status"] == "Fail"


def test_tool_invocation_and_usage():
    """A tool call is executed, its result returned to the model, and usage summed"""
    call = NS(id="1", function=NS(name="calculate_student_average",
                                  arguments=json.dumps({"student_id": "S001"})))
    client = MagicMock()
    client.chat.completions.create.side_effect = [reply(calls=[call]), reply("92.5")]
    tracker = CostTracker(1, 2)
    answer, _, used = ask("Average of S001?", [], retriever, df, tracker, client, "m")
    sent = client.chat.completions.create.call_args.kwargs["messages"][-1]
    assert answer == "92.5" and used == ["calculate_student_average"]
    assert json.loads(sent["content"])["average"] == 92.5
    assert (tracker.input_tokens, tracker.output_tokens, tracker.total_tokens) == (200, 40, 240)


def test_connection_error():
    """Connection failures become a readable error"""
    client = MagicMock()
    client.chat.completions.create.side_effect = APIConnectionError(request=MagicMock())
    with pytest.raises(AssistantError):
        ask("Passing grade?", [], retriever, df, CostTracker(), client, "m")


def test_missing_key(monkeypatch):
    """A missing API key is reported"""
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(AssistantError):
        create_client()


def test_empty_question():
    """Empty questions are rejected"""
    with pytest.raises(AssistantError):
        ask("  ", [], retriever, df, CostTracker())


def test_no_documents():
    """Without documents the assistant declines and uses no tokens"""
    tracker = CostTracker()
    answer, sources, _ = ask("Exam date?", [], Retriever([]), df, tracker)
    assert "cannot" in answer and not sources and tracker.total_tokens == 0


def test_cost():
    """1M input at $2 plus 0.5M output at $4 costs $4"""
    assert calculate_cost(1_000_000, 500_000, 2, 4) == 4


def test_reasoning_effort(monkeypatch):
    """The configured reasoning effort is sent with the request"""
    monkeypatch.setenv("OPENAI_REASONING_EFFORT", "none")
    client = MagicMock()
    client.chat.completions.create.return_value = reply("60")
    ask("Passing grade?", [], retriever, df, CostTracker(), client, "m")
    assert client.chat.completions.create.call_args.kwargs["reasoning_effort"] == "none"
