"""Entry point. Session 3 replaces the body of run() with a tool calling loop."""
import sys

from src.llm import MODEL, get_client

SYSTEM = "You are <agent name>. <What you do, for whom, and what you must never do.>"


def run(request: str) -> str:
    client = get_client()
    resp = client.messages.create(model=MODEL, max_tokens=500, system=SYSTEM,
                                  messages=[{"role": "user", "content": request}])
    return "".join(b.text for b in resp.content if b.type == "text")


if __name__ == "__main__":
    print(run(" ".join(sys.argv[1:]) or "Hello"))
