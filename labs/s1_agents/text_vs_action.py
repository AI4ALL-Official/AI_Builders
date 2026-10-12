"""Session 1 demo: generating text vs taking action.

Same request, two setups:
  A) a model with no tools. It can only write text, so any "I did it" is a claim.
  B) a model with a create_ticket tool. The action really happens, and we can
     check the database to prove it.

Run:  python labs/s1_agents/text_vs_action.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentkit.llm import MODEL, get_client, text_of
from agentkit.loop import run_agent
from agentkit.tools import CREATE_TICKET, SEARCH_TICKETS, connect, init_db

REQUEST = "My laptop screen is cracked and I can't work. Please create a ticket for j.chen."
SYSTEM = "You are the Brightline IT help desk assistant."


def ticket_count() -> int:
    conn = connect()
    n = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    conn.close()
    return n


def main():
    init_db(reset=True)
    client = get_client()

    print("=" * 70)
    print("A) TEXT ONLY: the model has no tools")
    print("=" * 70)
    before = ticket_count()
    resp = client.messages.create(model=MODEL, max_tokens=300, system=SYSTEM,
                                  messages=[{"role": "user", "content": REQUEST}])
    print("Model says:", text_of(resp))
    print(f"Tickets in database before: {before}, after: {ticket_count()}")
    print("=> If the model claimed it created a ticket, that claim was not true.\n")

    print("=" * 70)
    print("B) AGENT: the model can call create_ticket")
    print("=" * 70)
    before = ticket_count()
    result = run_agent(client, SYSTEM, REQUEST, [CREATE_TICKET, SEARCH_TICKETS])
    print("Agent says:", result.final_text)
    print(f"Tickets in database before: {before}, after: {ticket_count()}")
    print("=> The action happened, and we verified it outside the model.\n")

    print("Discussion: which of these would you trust? How would a user tell them apart?")


if __name__ == "__main__":
    main()
