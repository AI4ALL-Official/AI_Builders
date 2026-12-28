"""The one place this project talks to a model.

Two modes:
  * Mock mode (the default when no key is set): src/mock_llm.py, a rule-based
    stand-in. No key, no network, no cost.
  * Real mode: the Claude API. Needs AGENT_API_KEY in .env.

AGENT_MOCK=1 forces mock mode. AGENT_MOCK=0 forces real mode. Blank picks for you.

Why AGENT_API_KEY and not ANTHROPIC_API_KEY? Claude Code also looks for
ANTHROPIC_API_KEY, and if it finds one it bills that key instead of using your
Claude subscription. A separate name keeps the two apart.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_dotenv(path: Path = ROOT / ".env") -> None:
    """Read KEY=value lines from .env. Variables already set in the shell win."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_dotenv()

MODEL = os.getenv("AGENT_MODEL") or "claude-sonnet-5-5"
_announced = False


def mock_enabled() -> bool:
    flag = os.getenv("AGENT_MOCK", "").strip()
    if flag in ("0", "1"):
        return flag == "1"
    return not os.getenv("AGENT_API_KEY")


def get_client():
    """Return a client with a .messages.create(...) method."""
    global _announced
    if mock_enabled():
        from src.mock_llm import MockClient

        if not _announced:
            print("[mock model] No real model is being called.")
            if os.getenv("ANTHROPIC_API_KEY") and not os.getenv("AGENT_API_KEY"):
                print("[mock model] This project reads AGENT_API_KEY, not ANTHROPIC_API_KEY.")
            _announced = True
        return MockClient()

    key = os.getenv("AGENT_API_KEY")
    if not key:
        raise RuntimeError("AGENT_MOCK=0 needs a key. Set AGENT_API_KEY in .env, "
                           "or leave AGENT_MOCK blank to use the mock model.")
    import anthropic  # imported here so mock mode works without it

    return anthropic.Anthropic(api_key=key)


def to_dict(block) -> dict:
    """Turn a response block into a plain dict you can send back to the model."""
    if isinstance(block, dict):
        return block
    if block.type == "text":
        return {"type": "text", "text": block.text}
    if block.type == "tool_use":
        return {"type": "tool_use", "id": block.id, "name": block.name, "input": block.input}
    return block.model_dump()
