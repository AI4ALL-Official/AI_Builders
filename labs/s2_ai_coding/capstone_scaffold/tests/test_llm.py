"""These run on the mock model, so they never need a key or cost anything."""
import pytest

from src import agent, llm
from src.mock_llm import MockClient, tool_call

TICKET_TOOLS = [
    {"name": "search_tickets", "description": "Search tickets by keyword. Read only.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "close_ticket", "description": "Close one ticket by id. Changes data.",
     "input_schema": {"type": "object", "properties": {"ticket_id": {"type": "string"}}, "required": ["ticket_id"]}},
]


@pytest.fixture(autouse=True)
def clean_settings(monkeypatch):
    for name in ("AGENT_MOCK", "AGENT_API_KEY", "ANTHROPIC_API_KEY"):
        monkeypatch.delenv(name, raising=False)


def test_agent_runs_without_a_key():
    assert agent.run("hello")


def test_mode_selection(monkeypatch):
    assert llm.mock_enabled()
    monkeypatch.setenv("AGENT_API_KEY", "placeholder")
    assert not llm.mock_enabled()
    monkeypatch.setenv("AGENT_MOCK", "1")
    assert llm.mock_enabled()


def test_real_mode_without_a_key_explains_the_fix(monkeypatch):
    monkeypatch.setenv("AGENT_MOCK", "0")
    with pytest.raises(RuntimeError, match="AGENT_API_KEY"):
        llm.get_client()


def test_mock_requests_a_tool_then_uses_the_result():
    client = MockClient()
    messages = [{"role": "user", "content": "Search tickets about printers then close ticket T-1004"}]
    used = []
    for _ in range(5):
        response = client.messages.create(messages=messages, tools=TICKET_TOOLS)
        messages.append({"role": "assistant", "content": [llm.to_dict(b) for b in response.content]})
        if response.stop_reason != "tool_use":
            break
        call = response.content[0]
        used.append((call.name, call.input))
        messages.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": call.id, "content": f"{call.name} ok"}]})
    assert [name for name, _ in used] == ["search_tickets", "close_ticket"]
    assert used[1][1] == {"ticket_id": "T-1004"}
    assert "close_ticket ok" in response.content[0].text


def test_mock_can_be_scripted():
    client = MockClient(script=[tool_call("close_ticket", ticket_id="T-1"), "Closed."])
    assert client.messages.create().content[0].input == {"ticket_id": "T-1"}
    assert client.messages.create().content[0].text == "Closed."
