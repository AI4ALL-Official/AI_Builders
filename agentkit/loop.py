"""The full agent loop used from session 5 on.

Session 3 teaches a minimal version of this loop (labs/s3_tool_calling).
This one adds the controls from session 5: input and output guardrails,
permission scoping, action limits, loop detection, human approval, and an
audit trail. Every control is optional so you can switch them on one at a time
and see what each one changes.
"""
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from typing import Callable

from agentkit import guardrails as g
from agentkit.audit import AuditLog
from agentkit.llm import MODEL, to_dict
from agentkit.tools import DB_PATH, Tool, run_tool

Approver = Callable[[str, dict], str]   # returns "approve", "deny" or "queue"


@dataclass
class AgentResult:
    final_text: str
    steps: list[dict] = field(default_factory=list)
    stopped_reason: str = "end_turn"
    input_tokens: int = 0
    output_tokens: int = 0
    messages: list[dict] = field(default_factory=list)


# ---------------------------------------------------------------- approvers
def cli_approver(name: str, args: dict) -> str:
    print(f"\n  APPROVAL NEEDED: {name}({json.dumps(args)})")
    ans = input("  Approve? [y/N] ").strip().lower()
    return "approve" if ans in ("y", "yes") else "deny"


def auto_approve(name: str, args: dict) -> str:
    return "approve"


def auto_deny(name: str, args: dict) -> str:
    return "deny"


class PendingQueue:
    """Approval queue for apps where the reviewer is not the person chatting."""

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        with sqlite3.connect(db_path) as c:
            c.execute("""CREATE TABLE IF NOT EXISTS pending_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT, tool TEXT, args TEXT,
                requested_by TEXT, status TEXT DEFAULT 'pending', decided_by TEXT, result TEXT)""")

    def approver(self, requested_by: str) -> Approver:
        def _queue(name: str, args: dict) -> str:
            with sqlite3.connect(self.db_path) as c:
                c.execute("INSERT INTO pending_actions (tool, args, requested_by) VALUES (?,?,?)",
                          (name, json.dumps(args), requested_by))
            return "queue"
        return _queue

    def pending(self) -> list[dict]:
        with sqlite3.connect(self.db_path) as c:
            c.row_factory = sqlite3.Row
            return [dict(r) for r in c.execute("SELECT * FROM pending_actions WHERE status='pending'")]

    def decide(self, action_id: int, approve: bool, reviewer: str, tools: list[Tool],
               audit: AuditLog | None = None) -> str:
        with sqlite3.connect(self.db_path) as c:
            c.row_factory = sqlite3.Row
            row = c.execute("SELECT * FROM pending_actions WHERE id=?", (action_id,)).fetchone()
            if row is None or row["status"] != "pending":
                return "Not found or already decided."
            result = "denied by reviewer"
            if approve:
                result, _ = run_tool(tools, row["tool"], json.loads(row["args"]))
            c.execute("UPDATE pending_actions SET status=?, decided_by=?, result=? WHERE id=?",
                      ("approved" if approve else "denied", reviewer, result, action_id))
        if audit:
            audit.log("approval_decision", action_id=action_id, tool=row["tool"],
                      approved=approve, reviewer=reviewer, result=result)
        return result


# ---------------------------------------------------------------- the loop
def run_agent(client, system: str, user_message: str, tools: list[Tool], *,
              policy: g.Policy | None = None, audit: AuditLog | None = None,
              approver: Approver | None = None, guard_io: bool = False,
              sanitize_tools: bool = False, max_steps: int = 8,
              history: list[dict] | None = None, verbose: bool = True,
              model: str = MODEL) -> AgentResult:
    log = audit.log if audit else (lambda *a, **k: None)
    say = print if verbose else (lambda *a, **k: None)

    # 1. Input guardrail
    if guard_io:
        chk = g.check_input(user_message)
        log("input_check", allowed=chk.allowed, reasons=chk.reasons)
        if not chk.allowed:
            say(f"  [guardrail] input blocked: {chk.reasons}")
            return AgentResult("Sorry, I can't process that request. " + "; ".join(chk.reasons),
                               stopped_reason="input_blocked")
        if chk.reasons:
            say(f"  [guardrail] {chk.reasons}")
        user_message = chk.text
    log("user_input", text=user_message)

    # 2. Permission scoping: the model never sees tools outside the policy
    visible = [t for t in tools if policy is None or t.name in policy.allowed_tools]
    by_name = {t.name: t for t in visible}
    messages = list(history or []) + [{"role": "user", "content": user_message}]
    result = AgentResult("", messages=messages)
    calls_so_far: list[tuple[str, str]] = []
    consequential_done = 0

    for step in range(max_steps):
        resp = client.messages.create(model=model, max_tokens=1024, system=system,
                                      messages=messages, tools=[t.spec() for t in visible])
        result.input_tokens += resp.usage.input_tokens
        result.output_tokens += resp.usage.output_tokens
        log("model_call", step=step, stop_reason=resp.stop_reason,
            input_tokens=resp.usage.input_tokens, output_tokens=resp.usage.output_tokens)
        blocks = [to_dict(b) for b in resp.content]
        messages.append({"role": "assistant", "content": blocks})

        tool_uses = [b for b in blocks if b["type"] == "tool_use"]
        if resp.stop_reason != "tool_use" or not tool_uses:
            text = "".join(b.get("text", "") for b in blocks if b["type"] == "text").strip()
            if guard_io:
                text, reasons = g.filter_output(text)
                if reasons:
                    log("output_filter", reasons=reasons)
                    say(f"  [guardrail] {reasons}")
            log("final", text=text)
            result.final_text = text
            return result

        tool_results = []
        for tu in tool_uses:
            name, args = tu["name"], tu["input"]
            sig = name + json.dumps(args, sort_keys=True)
            tool = by_name.get(name)
            is_conseq = bool(tool and tool.consequential)
            say(f"  -> {name}({json.dumps(args)})")
            log("tool_request", tool=name, args=args)

            # 3. Policy: permissions, limits, loop detection
            blocked = None
            if policy:
                blocked = policy.check_call(name, calls_so_far, consequential_done, is_conseq, sig)
            elif sum(1 for _, s in calls_so_far if s == sig) >= 3:
                blocked = "same call repeated 3 times; stopping a likely loop"

            # 4. Human approval
            if blocked is None and policy and name in policy.approval_required:
                decision = (approver or auto_deny)(name, args)
                log("approval", tool=name, args=args, decision=decision)
                if decision == "deny":
                    blocked = "a human reviewer denied this action"
                elif decision == "queue":
                    blocked = "queued for human approval; tell the user it is pending review"

            calls_so_far.append((name, sig))
            if blocked:
                say(f"     [blocked] {blocked}")
                log("tool_blocked", tool=name, reason=blocked)
                # Treat a human denial as a normal result. Treat limits and loops as errors.
                out = f"Not executed: {blocked}."
                is_err = not ("human" in blocked or "queued" in blocked)
                if "loop" in blocked or "limit" in blocked:
                    result.stopped_reason = blocked
            else:
                out, is_err = run_tool(visible, name, args)
                if is_conseq and not is_err:
                    consequential_done += 1
                log("tool_result", tool=name, is_error=is_err, output=out[:2000])

            # 5. Tool output is untrusted data
            if sanitize_tools and not blocked:
                out, hits = g.sanitize_tool_output(out)
                if hits:
                    say("     [guardrail] removed possible prompt injection from tool output")
                    log("tool_output_sanitized", tool=name, patterns=hits)

            short = out if len(out) < 160 else out[:157] + "..."
            say(f"     <- {short}")
            result.steps.append({"tool": name, "args": args, "output": out, "error": is_err,
                                 "blocked": blocked})
            tool_results.append({"type": "tool_result", "tool_use_id": tu["id"],
                                 "content": out, "is_error": is_err})
        messages.append({"role": "user", "content": tool_results})

        if result.stopped_reason != "end_turn":
            result.final_text = f"Stopped: {result.stopped_reason}. A person should take it from here."
            log("final", text=result.final_text, stopped=True)
            return result

    result.stopped_reason = f"max_steps ({max_steps}) reached"
    result.final_text = "Stopped after too many steps. A person should take it from here."
    log("final", text=result.final_text, stopped=True)
    return result
