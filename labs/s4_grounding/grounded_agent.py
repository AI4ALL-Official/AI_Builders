"""Session 4: connect retrieval to the agent as a tool.

The agent now has search_kb alongside the ticket tools. The system prompt tells
it to answer policy questions only from retrieved passages and to cite them.

Run:
    python labs/s4_grounding/grounded_agent.py
    python labs/s4_grounding/grounded_agent.py "What should I do if I get MFA prompts I didn't request?"

Compare with prompting alone: ask the same question to a model with no
retrieval (labs/s1_agents/text_vs_action.py style). Which answer could you
defend to your security team?
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentkit.llm import get_client
from agentkit.loop import run_agent
from agentkit.rag import make_kb_tool
from agentkit.tools import CREATE_TICKET, GET_TICKET, SEARCH_TICKETS, init_db

SYSTEM = """You are the Brightline IT help desk agent.
For questions about policy or how to do something, call search_kb first and answer ONLY from the
returned passages. Cite the source file in brackets, like [source: mfa_policy.md].
If the passages do not answer the question, say so and offer to open a ticket. Do not guess."""

QUESTIONS = [
    "I got a new phone. How do I get back into my authenticator?",
    "How long is the review for new software that is not in the catalog?",
    "Can I paste customer records into an AI chatbot?",
]

if __name__ == "__main__":
    init_db(reset=True)
    client = get_client()
    tools = [make_kb_tool(), SEARCH_TICKETS, GET_TICKET, CREATE_TICKET]
    for q in sys.argv[1:] and [" ".join(sys.argv[1:])] or QUESTIONS:
        print("\nUSER:", q)
        result = run_agent(client, SYSTEM, q, tools)
        print("AGENT:", result.final_text)
