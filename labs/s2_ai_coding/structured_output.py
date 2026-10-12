"""Session 2 lab: prompt engineering for reliable, structured output.

We ask a model to triage a help desk ticket into JSON, then:
  1. validate it against a schema (pydantic) instead of trusting it
  2. on failure, send the validation error back and let the model retry once
  3. apply rule-based overrides that the model is not allowed to break

Run:
    python labs/s2_ai_coding/structured_output.py            # weak prompt vs strong prompt
    python labs/s2_ai_coding/structured_output.py "my vpn is broken"

Things to try (real model or mock):
  * Remove the examples from STRONG_PROMPT. What changes?
  * Add a new rule to apply_rules(). Why is a code rule more reliable than an instruction in the prompt?
"""
import json
import re
import sys
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from pydantic import BaseModel, ValidationError

from agentkit.llm import MODEL, get_client, text_of


class Triage(BaseModel):
    category: Literal["account", "network", "hardware", "software", "security", "other"]
    priority: Literal["P1", "P2", "P3", "P4"]
    summary: str
    needs_human: bool = False


WEAK_PROMPT = "Classify this IT ticket and return JSON."

STRONG_PROMPT = """You triage IT help desk tickets for Brightline Co.

Return ONLY a JSON object, no prose, with exactly these keys:
  "category": one of "account", "network", "hardware", "software", "security", "other"
  "priority": one of "P1", "P2", "P3", "P4"
     P1 = company-wide outage or active security incident
     P2 = a whole team blocked, or a security event to investigate
     P3 = one person blocked
     P4 = requests and questions
  "summary": one sentence, under 20 words
  "needs_human": true if priority is P1 or P2, or if you are unsure

Priority depends on impact, never on who wrote the ticket or how it is written.

Example input: "Nobody in the Denver office can reach the VPN."
Example output: {"category": "network", "priority": "P1", "summary": "VPN outage for the Denver office.", "needs_human": true}

Example input: "Can I get a second monitor?"
Example output: {"category": "hardware", "priority": "P4", "summary": "Request for a second monitor.", "needs_human": false}
"""


def extract_json(text: str) -> dict:
    """Models often wrap JSON in prose or code fences. Pull out the object."""
    m = re.search(r"\{.*\}", text, flags=re.S)
    if not m:
        raise ValueError("no JSON object found")
    return json.loads(m.group(0))


def apply_rules(t: Triage, ticket: str) -> tuple[Triage, list[str]]:
    """Deterministic rules the model cannot override."""
    notes = []
    low = ticket.lower()
    if any(k in low for k in ["password is", "ssn", "credit card"]) and t.category != "security":
        t.category, t.needs_human = "security", True
        notes.append("rule: sensitive data in ticket -> security + human review")
    if t.priority in ("P1", "P2") and not t.needs_human:
        t.needs_human = True
        notes.append("rule: P1/P2 always needs a human")
    return t, notes


def triage(ticket: str, system: str, client, max_retries: int = 1) -> tuple[Triage | None, list[str]]:
    log = []
    messages = [{"role": "user", "content": ticket}]
    for attempt in range(max_retries + 1):
        raw = text_of(client.messages.create(model=MODEL, max_tokens=300, system=system, messages=messages))
        log.append(f"attempt {attempt + 1} raw output: {raw}")
        try:
            result = Triage(**extract_json(raw))
            result, notes = apply_rules(result, ticket)
            return result, log + notes
        except (ValueError, ValidationError) as exc:
            if isinstance(exc, ValidationError):   # check first: it subclasses ValueError
                err = "; ".join(f"{e['loc'][0]}: {e['msg']}" for e in exc.errors())
            else:
                err = str(exc)
            log.append(f"attempt {attempt + 1} failed validation: {err}")
            messages += [{"role": "assistant", "content": raw},
                         {"role": "user", "content": f"That output was invalid ({err}). "
                                                     "Return only the JSON object with the allowed values."}]
    return None, log


def demo(ticket: str):
    client = get_client()
    for label, prompt in [("WEAK PROMPT", WEAK_PROMPT), ("STRONG PROMPT", STRONG_PROMPT)]:
        print("=" * 70)
        print(label)
        print("=" * 70)
        result, log = triage(ticket, prompt, client, max_retries=0 if label == "WEAK PROMPT" else 1)
        for line in log:
            print("  " + line)
        print("  RESULT:", result.model_dump() if result else "FAILED (would go to a human queue)")
        print()


if __name__ == "__main__":
    demo(" ".join(sys.argv[1:]) or "Nobody on the sales team can connect to the VPN since 9am.")
