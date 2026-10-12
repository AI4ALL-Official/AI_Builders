"""Session 3 debugging lab: wrong tool choices and loops.

Part A: tool descriptions are part of the prompt.
  The same five requests run against two tool sets that call the SAME functions.
  Only the names and descriptions differ. Count how often each set picks the
  tool we expected.

Part B: a tool that keeps failing.
  The model retries a failing call. Without a loop guard it would spin until the
  step limit (or your budget) runs out.

Run: python labs/s3_tool_calling/debug_tool_choice.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentkit.llm import MODEL, get_client, to_dict
from agentkit.loop import run_agent
from agentkit.tools import (CREATE_TICKET, GET_TICKET, SEARCH_TICKETS, UPDATE_TICKET, Tool,
                            init_db)

# Same functions, vague names and descriptions
VAGUE = [
    Tool("lookup", "Gets data.", SEARCH_TICKETS.input_schema, SEARCH_TICKETS.fn),
    Tool("fetch", "Gets data by id.", GET_TICKET.input_schema, GET_TICKET.fn),
    Tool("handle", "Handles a ticket request.", CREATE_TICKET.input_schema, CREATE_TICKET.fn, True),
    Tool("process", "Processes tickets.", UPDATE_TICKET.input_schema, UPDATE_TICKET.fn, True),
]
CLEAR = [SEARCH_TICKETS, GET_TICKET, CREATE_TICKET, UPDATE_TICKET]
ALIAS = {"lookup": "search_tickets", "fetch": "get_ticket", "handle": "create_ticket", "process": "update_ticket"}

CASES = [
    ("Find any tickets that mention Outlook crashing", "search_tickets"),
    ("Show me the full details for ticket T-1012", "get_ticket"),
    ("My headset is broken, please open a new ticket", "create_ticket"),
    ("Close ticket T-1016, the monitor was delivered", "update_ticket"),
    ("Is anyone else reporting wifi problems in conference rooms?", "search_tickets"),
]


def first_tool_choice(client, tools, request):
    resp = client.messages.create(model=MODEL, max_tokens=300, system="You are a help desk agent.",
                                  messages=[{"role": "user", "content": request}],
                                  tools=[t.spec() for t in tools])
    for b in map(to_dict, resp.content):
        if b["type"] == "tool_use":
            return b["name"]
    return "(no tool)"


def part_a(client):
    print("PART A: tool choice with vague vs clear descriptions\n")
    for label, tools in [("VAGUE", VAGUE), ("CLEAR", CLEAR)]:
        correct = 0
        print(f"{label} tool set")
        for request, expected in CASES:
            chosen = first_tool_choice(client, tools, request)
            ok = ALIAS.get(chosen, chosen) == expected
            correct += ok
            print(f"  {'OK  ' if ok else 'MISS'} {request[:55]:<55} -> {chosen}")
        print(f"  score: {correct}/{len(CASES)}\n")


def part_b(client):
    print("PART B: a failing tool and a loop guard\n")
    result = run_agent(client, "You are a help desk agent.", "Show me ticket T-9999",
                       [GET_TICKET], max_steps=10)
    print(f"\n  stopped_reason: {result.stopped_reason}")
    print(f"  tool calls made: {len(result.steps)}")
    print("  Discuss: what should the agent have done after the first error?")


if __name__ == "__main__":
    init_db(reset=True)
    c = get_client()
    part_a(c)
    part_b(c)
