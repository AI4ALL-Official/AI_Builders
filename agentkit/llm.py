"""Model client factory used by every lab.

Two modes:
  * Real mode: uses the Anthropic Python SDK. Needs AGENT_API_KEY.
  * Mock mode: a small rule-based stand-in (agentkit/mock_llm.py) that returns
    responses in the same shape as the real API. It lets every lab run on a
    locked-down laptop with no key and no network, and it makes class demos
    repeatable. It follows fixed rules and is meant for teaching only.

Mock mode turns on when AGENT_MOCK=1, or automatically when no API key is set.

The key is called AGENT_API_KEY, not ANTHROPIC_API_KEY, on purpose. Claude Code
also looks for ANTHROPIC_API_KEY and would bill it instead of using the
learner's Claude subscription.

To use a different provider, write a small adapter that exposes
client.messages.create(...) and returns objects with .content, .stop_reason
and .usage, then return it from get_client().
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_dotenv(path: Path = ROOT / ".env") -> None:
    """Minimal .env loader so learners do not need python-dotenv."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv()

MODEL = os.getenv("AGENT_MODEL", "claude-sonnet-5-5")
_announced = False


def mock_enabled() -> bool:
    flag = os.getenv("AGENT_MOCK", "").strip()
    if flag == "1":
        return True
    if flag == "0":
        return False
    return not os.getenv("AGENT_API_KEY")


def get_client(mock: bool | None = None):
    """Return a client with a .messages.create(...) method."""
    global _announced
    if mock is None:
        mock = mock_enabled()
    if mock:
        from agentkit.mock_llm import MockClient

        if not _announced:
            print("[agentkit] Using the MOCK model (no API key found or AGENT_MOCK=1).\n")
            if os.getenv("ANTHROPIC_API_KEY") and not os.getenv("AGENT_API_KEY"):
                print("[agentkit] The course reads AGENT_API_KEY, not ANTHROPIC_API_KEY.\n")
            _announced = True
        return MockClient(bias=os.getenv("AGENT_MOCK_BIAS", "0") == "1")
    key = os.getenv("AGENT_API_KEY")
    if not key:
        raise RuntimeError("Real mode needs a key. Set AGENT_API_KEY in .env, "
                           "or leave AGENT_MOCK blank to use the mock model.")
    import anthropic  # imported lazily so mock mode needs no install

    return anthropic.Anthropic(api_key=key)


def to_dict(block) -> dict:
    """Convert an SDK or mock content block into a plain dict we can resend."""
    if isinstance(block, dict):
        return block
    if block.type == "text":
        return {"type": "text", "text": block.text}
    if block.type == "tool_use":
        return {"type": "tool_use", "id": block.id, "name": block.name, "input": block.input}
    if hasattr(block, "model_dump"):
        return block.model_dump()
    return {"type": block.type}


def text_of(response) -> str:
    """Join the text blocks of a response."""
    return "".join(b.text for b in response.content if getattr(b, "type", "") == "text").strip()


def ask(prompt: str, system: str = "", client=None, max_tokens: int = 1024) -> str:
    """One-shot helper: send a single prompt, get text back."""
    client = client or get_client()
    kwargs = {"model": MODEL, "max_tokens": max_tokens,
              "messages": [{"role": "user", "content": prompt}]}
    if system:
        kwargs["system"] = system
    return text_of(client.messages.create(**kwargs))
