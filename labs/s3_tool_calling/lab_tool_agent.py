"""Session 3 lab: the tool calling loop, written out in full.

The whole idea of an agent fits in one loop:
    1. send the conversation + tool descriptions to the model
    2. if the model asks for a tool, run it and send back the result
    3. repeat until the model answers in plain text, or a stop condition hits

Run:
    python labs/s3_tool_calling/lab_tool_agent.py
    python labs/s3_tool_calling/lab_tool_agent.py "Look up ticket T-1004 then close it"

YOUR TURN (guided build):
  1. Read the loop below and label each numbered step in the comments.
  2. Add a third tool (e.g. get_ticket is already written in agentkit/tools.py).
  3. Lower MAX_STEPS to 1. What happens on a two-step request? Why is a stop
     condition still better than no stop condition?
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentkit.llm import MODEL, get_client, to_dict
from agentkit.tools import CREATE_TICKET, SEARCH_TICKETS, init_db, run_tool

SYSTEM = """You are the Brightline IT help desk agent.
Use tools to look things up and to act. Never claim you did something unless a tool result confirms it.
Before creating a ticket, search for duplicates. Be brief."""

TOOLS = [SEARCH_TICKETS, CREATE_TICKET]   # start with two tools
MAX_STEPS = 6                              # stopping condition: never loop forever


def run(request: str) -> str:
    client = get_client()
    messages = [{"role": "user", "content": request}]

    for step in range(MAX_STEPS):
        # (1) model sees the conversation and the tool descriptions
        response = client.messages.create(
            model=MODEL, max_tokens=1024, system=SYSTEM,
            messages=messages, tools=[t.spec() for t in TOOLS])
        blocks = [to_dict(b) for b in response.content]
        messages.append({"role": "assistant", "content": blocks})

        # (2) no tool requested: we are done
        if response.stop_reason != "tool_use":
            return "".join(b.get("text", "") for b in blocks if b["type"] == "text")

        # (3) run every tool the model asked for and collect the results
        results = []
        for b in blocks:
            if b["type"] != "tool_use":
                continue
            print(f"  step {step + 1}: {b['name']}({json.dumps(b['input'])})")
            output, is_error = run_tool(TOOLS, b["name"], b["input"])
            print(f"           -> {output[:150]}")
            results.append({"type": "tool_result", "tool_use_id": b["id"],
                            "content": output, "is_error": is_error})

        # (4) results go back to the model as a user turn, then loop
        messages.append({"role": "user", "content": results})

    return f"Stopped after {MAX_STEPS} steps without finishing. Escalate to a person."


if __name__ == "__main__":
    init_db(reset=True)
    requests = sys.argv[1:] and [" ".join(sys.argv[1:])] or [
        "Are there any open tickets about VPN problems?",
        "Search for tickets about printers then create a ticket: the floor 2 printer is broken, for r.kim",
    ]
    for r in requests:
        print("\nUSER:", r)
        print("AGENT:", run(r))
