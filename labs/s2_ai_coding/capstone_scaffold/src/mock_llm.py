"""A small rule-based stand-in for a model, so this project runs with no API key.

It works with whatever tools you define. It is not intelligent:
  * It picks the tool whose name and description share the most words with the
    request, so clear tool descriptions matter here too.
  * It fills in tool inputs from the input schema: allowed values (enum) and
    numbers found in the request, ids such as T-1004, otherwise the request text.
  * "Do this, then do that" becomes one tool call per part.
  * Its final answer repeats what the tools returned.

It cannot judge, classify, or write. To test exact behavior, script it:

    from src.mock_llm import MockClient, tool_call
    client = MockClient(script=[tool_call("close_ticket", ticket_id="T-1004"), "Closed."])

Each messages.create(...) call then returns the next item in the script.
"""
import json
import re
from dataclasses import dataclass, field
from itertools import count

_ids = count(1)

STOP = set("""a an the to of for and or in on at is are be it i my me we our you your this that
with can could would should please do does did have has from by as about what which who how when
where any all some use when returns return data tool""".split())


@dataclass
class TextBlock:
    text: str
    type: str = "text"


@dataclass
class ToolUseBlock:
    name: str
    input: dict
    id: str = field(default_factory=lambda: f"toolu_mock_{next(_ids):04d}")
    type: str = "tool_use"


@dataclass
class Usage:
    input_tokens: int
    output_tokens: int


@dataclass
class Response:
    content: list
    stop_reason: str
    usage: Usage
    model: str = "mock"


def tool_call(name: str, **inputs) -> ToolUseBlock:
    """A scripted tool request, for tests."""
    return ToolUseBlock(name, inputs)


def _words(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower().replace("_", " "))
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w
            for w in words if w not in STOP and len(w) > 1}


def _as_dict(block) -> dict:
    return block if isinstance(block, dict) else vars(block)


def _text(content) -> str:
    if isinstance(content, str):
        return content
    blocks = [_as_dict(b) for b in content or []]
    return "\n".join(b.get("text") or _text(b.get("content", "")) for b in blocks)


def _pick_tool(request: str, tools: list[dict]) -> dict | None:
    """Most shared words wins. A word in the tool's name counts double."""
    want = _words(request)
    best, best_score = None, 0
    for tool in tools:
        name = _words(tool["name"])
        score = 2 * len(want & name) + len(want & (_words(tool.get("description", "")) - name))
        if score > best_score:
            best, best_score = tool, score
    return best


def _fill_inputs(tool: dict, request: str) -> dict:
    schema = tool.get("input_schema", {})
    required = schema.get("required", [])
    ids = re.findall(r"\b[A-Za-z]+-\d+\b", request)
    numbers = re.findall(r"(?<![\w-])\d+(?:\.\d+)?\b", request)
    inputs = {}
    for name, spec in schema.get("properties", {}).items():
        kind, value = spec.get("type"), None
        if "enum" in spec:
            value = next((v for v in spec["enum"] if str(v).lower().replace("_", " ") in request.lower()),
                         spec["enum"][0] if name in required else None)
        elif kind in ("integer", "number"):
            if numbers:
                number = float(numbers.pop(0))
                value = int(number) if kind == "integer" else number
            elif name in required:
                value = 1
        elif name in required:
            is_id = name == "id" or name.endswith("_id")
            value = {"boolean": True, "array": [], "object": {}}.get(
                kind, ids[0] if is_id and ids else request)
        if value is not None:
            inputs[name] = value
    return inputs


class _Messages:
    def __init__(self, script=None):
        self.script = None if script is None else list(script)

    def create(self, messages=None, system="", tools=None, **_):
        messages, tools = messages or [], tools or []
        if self.script is not None:
            if not self.script:
                raise AssertionError("The mock script ran out: the agent made more model calls than expected.")
            block = self.script.pop(0)
        else:
            block = self._next_block(messages, tools)
        if isinstance(block, str):
            block = TextBlock(block)
        size_in = len(str(system)) + len(json.dumps(messages, default=str))
        usage = Usage(max(1, size_in // 4), max(1, len(str(block)) // 4))
        return Response([block], "tool_use" if block.type == "tool_use" else "end_turn", usage)

    def _next_block(self, messages: list, tools: list):
        # Find the latest user request, and the tool results that came after it.
        request, results = "", []
        for m in messages:
            if m["role"] != "user":
                continue
            found = [] if isinstance(m["content"], str) else [
                b for b in map(_as_dict, m["content"]) if b.get("type") == "tool_result"]
            if found:
                results += found
            else:
                request, results = _text(m["content"]), []

        if results and results[-1].get("is_error"):
            return f"That did not work: {_text(results[-1].get('content', ''))}"

        # One tool call per part of the request, in order.
        parts = [p.strip(" ,.") for p in re.split(r"\b(?:and then|then)\b|;", request, flags=re.I)]
        parts = [p for p in parts if p]
        picks = [(tool, part) for part in parts if (tool := _pick_tool(part, tools))]
        if len(results) < len(picks):
            tool, part = picks[len(results)]
            return ToolUseBlock(tool["name"], _fill_inputs(tool, part))

        if results:
            return "Here is what the tools returned:\n" + "\n".join(
                f"- {_text(r.get('content', ''))}" for r in results)
        if tools:
            return "I don't know. None of my tools match that request."
        return f"(mock model, no tools yet) You asked: {request[:200]}"


class MockClient:
    """Drop-in for anthropic.Anthropic() in this project."""

    def __init__(self, script=None):
        self.messages = _Messages(script)
