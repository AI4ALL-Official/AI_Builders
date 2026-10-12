"""The one place this project talks to a model provider."""
import os

MODEL = os.getenv("AGENT_MODEL", "claude-sonnet-5-5")


def get_client():
    import anthropic
    return anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
