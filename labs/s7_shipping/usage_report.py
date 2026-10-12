"""Session 7: operational view of a running agent, built from the audit log.

Answers the questions people ask once an agent is live:
  How many runs? Which tools? How often did it get blocked or stop early?
  How much does it cost? Who is using it?

Run: python labs/s7_shipping/usage_report.py [path/to/audit.jsonl]

Prices are EXAMPLES. Look up current per-token pricing for the model you use
and set PRICE_IN_PER_MTOK / PRICE_OUT_PER_MTOK (US dollars per million tokens).
"""
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from agentkit.audit import DEFAULT_LOG, read_log

PRICE_IN = float(os.getenv("PRICE_IN_PER_MTOK", "3.00"))     # example only
PRICE_OUT = float(os.getenv("PRICE_OUT_PER_MTOK", "15.00"))  # example only


def main(path: Path):
    events = read_log(path)
    if not events:
        print(f"No events in {path}. Run labs/s5_guardrails/safe_agent.py first.")
        return
    runs = defaultdict(list)
    for e in events:
        runs[e["run_id"]].append(e)

    tools = Counter(e["tool"] for e in events if e["event"] == "tool_request")
    blocked = Counter(e["reason"].split(";")[0] for e in events if e["event"] == "tool_blocked")
    users = Counter(e["user"] for e in events if e["event"] == "user_input")
    tin = sum(e.get("input_tokens", 0) for e in events if e["event"] == "model_call")
    tout = sum(e.get("output_tokens", 0) for e in events if e["event"] == "model_call")
    stopped = sum(1 for e in events if e["event"] == "final" and e.get("stopped"))
    input_blocks = sum(1 for e in events if e["event"] == "input_check" and not e["allowed"])
    approvals = Counter(e["decision"] for e in events if e["event"] == "approval")
    cost = tin / 1e6 * PRICE_IN + tout / 1e6 * PRICE_OUT
    n = len(runs)

    print(f"Audit log: {path}")
    print(f"Period: {events[0]['ts']}  to  {events[-1]['ts']}\n")
    print(f"Runs: {n}   Users: {len(users)}   Model calls: {sum(1 for e in events if e['event'] == 'model_call')}")
    print(f"Tokens: {tin:,} in / {tout:,} out   Estimated cost: ${cost:.4f}  (${cost / n:.5f} per run)")
    print(f"Runs stopped early: {stopped}   Inputs blocked: {input_blocks}")
    print(f"Approvals: {dict(approvals) or 'none'}")
    print("\nTool calls:")
    for t, c in tools.most_common():
        print(f"  {t:<18} {c}")
    print("\nBlocked actions:")
    for r, c in blocked.most_common() or [("none", 0)]:
        print(f"  {c:>3}  {r}")
    print("\nTop users:", ", ".join(f"{u} ({c})" for u, c in users.most_common(5)))
    print("\nIf you ran this weekly, what number would make you pause the agent?")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_LOG)
