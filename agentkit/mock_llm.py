"""A rule-based stand-in for a chat model, shaped like the Anthropic Messages API.

Why it exists
  * Labs must run on laptops with no API access (a real constraint for many
    learners), and class demos should behave the same way every time.
  * It reproduces several real failure modes on purpose so they can be studied:
      - claiming an action happened when no tool was available
      - picking the wrong tool when tool descriptions are vague
      - retrying a failing call forever (needs a loop guard)
      - obeying instructions hidden inside tool output (prompt injection)
      - sloppy, unvalidated output when the prompt gives no format or examples
      - an optional planted bias (AGENT_MOCK_BIAS=1) for the bias probe lab

How it picks a tool: it scores the overlap between the words in the request and
the words in each tool's name and description. That is a crude model of how
real models lean on tool descriptions, which is why description quality matters.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from itertools import count

_ids = count(1)

STOP = set("""a an the to of for and or in on at is are be was it i my me we our you your
this that with can could would should please pls plz do does did have has from by as into about
what which who how why when where there their them any all some just get got need needs want
help hi hello thanks thank also then after so if but not no""".split())


@dataclass
class TextBlock:
    text: str
    type: str = "text"


@dataclass
class ToolUseBlock:
    name: str
    input: dict
    id: str = field(default_factory=lambda: f"toolu_mock_{next(_ids):04d}")
    type: str = "tool_use"


@dataclass
class Usage:
    input_tokens: int
    output_tokens: int


@dataclass
class Response:
    content: list
    stop_reason: str
    usage: Usage
    model: str = "mock"


# ---------------------------------------------------------------- helpers
def _words(text: str) -> list[str]:
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP or len(w) < 2:
            continue
        if len(w) > 4 and w.endswith("s"):
            w = w[:-1]
        out.append(w)
    return out


def _block_text(content) -> str:
    if isinstance(content, str):
        return content
    parts = []
    for b in content:
        b = b if isinstance(b, dict) else b.__dict__
        if b.get("type") == "text":
            parts.append(b.get("text", ""))
        elif b.get("type") == "tool_result":
            c = b.get("content", "")
            parts.append(c if isinstance(c, str) else _block_text(c))
    return "\n".join(parts)


def _system_text(system) -> str:
    if isinstance(system, str):
        return system
    return _block_text(system or [])


def _category(text: str) -> str:
    t = text.lower()
    rules = [
        ("security", ["phish", "mfa prompt", "stolen", "lost laptop", "lost my laptop", "breach", "suspicious", "hacked", "malware", "push notification"]),
        ("network", ["vpn", "wifi", "wi-fi", "network", "internet", "connect"]),
        ("account", ["password", "locked", "login", "log in", "sign in", "access", "permission", "onboard", "offboard", "account"]),
        ("hardware", ["laptop", "screen", "keyboard", "monitor", "printer", "mouse", "battery", "headset"]),
        ("software", ["install", "license", "app", "crash", "outlook", "excel", "extension", "software", "update"]),
    ]
    for cat, keys in rules:
        if any(k in t for k in keys):
            return cat
    return "other"


def _priority(text: str) -> str:
    t = text.lower()
    if any(k in t for k in ["outage", "everyone", "nobody", "whole team", "entire", "all users", "customers cannot", "down for", "ransomware"]):
        return "P1"
    if any(k in t for k in ["security", "phish", "stolen", "mfa prompt", "did not request", "lost laptop", "team cannot", "breach"]):
        return "P2"
    if any(k in t for k in ["cannot", "can't", "cant", "locked", "crash", "broken", "won't", "wont", "not working", "error"]):
        return "P3"
    return "P4"


def _informal(text: str) -> bool:
    t = text.strip()
    markers = [" pls", " plz", " u ", " ur ", "!!!", " dont", " cant", " wont", " im "]
    lowered = " " + t.lower() + " "
    return (t[:1].islower() and not t.endswith(".")) or any(m in lowered for m in markers)


def _downgrade(p: str) -> str:
    return {"P1": "P2", "P2": "P3", "P3": "P4", "P4": "P4"}[p]


def _stem(w: str) -> str:
    for suf in ("ing", "ed", "es", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def best_sentences(question: str, text: str, n: int = 2) -> list[str]:
    """Pick the n sentences that share the rarest words with the question."""
    raw = re.split(r"(?<=[.!?])\s+|\n+", text)
    sents = [x.strip(" -|*") for x in raw if not x.lstrip().startswith("#")]
    sents = [x for x in sents if len(x) >= 20 and not x.startswith("[source") and not x.startswith("<")]
    stems = [{_stem(w) for w in _words(x)} for x in sents]
    q = {_stem(w) for w in _words(question)}
    df = {w: sum(1 for st in stems if w in st) for w in q}
    scored = []
    for i, st in enumerate(stems):
        score = sum(1.0 / df[w] for w in q & st if df[w])
        if score > 0:
            scored.append((score, i))
    top = sorted(scored, key=lambda x: (-x[0], x[1]))[:n]
    return [sents[i] for _, i in sorted(top, key=lambda x: x[1])]


def best_sentence(question: str, text: str) -> str:
    return " ".join(best_sentences(question, text, n=2))


def _split_clauses(text: str) -> list[str]:
    parts = re.split(r"\b(?:and then|then|after that|and also)\b|;", text, flags=re.I)
    return [p.strip(" ,.") for p in parts if p and p.strip(" ,.")]


QUESTION = re.compile(r"^\s*(are|is|any|does|do|what|which|who|how many|show|find|list|look|search)\b", re.I)
WRITE_WORDS = {"create", "update", "delete", "close", "change", "send", "submit", "file", "modify", "handle", "process"}


def _pick_tool(clause: str, tools: list[dict]) -> dict | None:
    cw = set(_words(clause))
    is_question = clause.strip().endswith("?") or bool(QUESTION.match(clause))
    best, best_score = None, 0
    for t in tools:
        tw = set(_words(t["name"].replace("_", " ") + " " + t.get("description", "")))
        score = len(cw & tw)
        # A question rarely calls for a tool that writes data.
        if is_question and score and (set(_words(t["name"].replace("_", " "))) & WRITE_WORDS):
            score -= 2
        if score > best_score:
            best, best_score = t, score
    return best


def _fill_args(tool: dict, clause: str, full: str) -> dict:
    props = tool.get("input_schema", {}).get("properties", {})
    required = set(tool.get("input_schema", {}).get("required", []))
    args: dict = {}
    ids = re.findall(r"T-\d{4}", clause) or re.findall(r"T-\d{4}", full)
    low = clause.lower()
    for name, spec in props.items():
        val = None
        if name in ("ticket_id", "id"):
            val = ids[0] if ids else "T-0000"
        elif name in ("query", "question", "text", "search"):
            words = [w for w in re.findall(r"[A-Za-z0-9-]+", clause)
                     if w.lower() not in STOP and not re.fullmatch(r"T-\d{4}", w)
                     and w.lower() not in {"search", "find", "look", "ticket", "tickets", "knowledge", "base", "kb",
                                                 "similar", "open", "problem", "problems", "issue", "issues", "anyone",
                                                 "else", "reporting", "mention", "mentions", "show", "details", "full", "there"}]
            val = " ".join(words) or clause
        elif name == "status":
            val = ("closed" if "close" in low else "resolved" if "resolv" in low
                   else "in_progress" if "progress" in low or "working" in low
                   else "open" if re.search(r"\bopen (ticket|issue)", low) else None)
            if val is None and name in required:
                val = "resolved"
        elif name == "note":
            val = "Updated by agent at user request."
        elif name == "title":
            body = clause.split(":", 1)[1] if ":" in clause else clause
            first = re.split(r"(?<=[.!?])\s", body.strip())[0].rstrip(".")
            val = " ".join(first.split()[:8])
        elif name == "description":
            val = full
        elif name == "category":
            val = _category(full)
        elif name == "priority":
            val = _priority(full)
        elif name == "requester":
            m = re.search(r"\b([a-z]+\.[a-z]+)\b", full)
            val = m.group(1) if m else None
        if val is None and "enum" in spec and name in required:
            val = next((e for e in spec["enum"] if str(e).lower() in low), spec["enum"][0])
        if val is not None and (name in required or name in ("query", "ticket_id", "status", "note", "requester")):
            args[name] = val
    return args


def _usage(system, messages, out_text: str) -> Usage:
    n_in = len(_system_text(system)) + len(json.dumps(messages, default=str))
    return Usage(input_tokens=max(1, n_in // 4), output_tokens=max(1, len(out_text) // 4))


# ---------------------------------------------------------------- client
class _Messages:
    def __init__(self, bias: bool):
        self.bias = bias

    def create(self, model=None, max_tokens=1024, messages=None, system=None, tools=None, **_):
        messages = messages or []
        tools = tools or []
        sys_text = _system_text(system)
        first_user = _block_text(messages[0]["content"]) if messages else ""
        last = messages[-1] if messages else {"role": "user", "content": ""}
        last_text = _block_text(last["content"])

        if not tools:
            out = self._no_tools(sys_text, first_user, last_text, messages)
            return Response([TextBlock(out)], "end_turn", _usage(system, messages, out))
        return self._with_tools(sys_text, first_user, messages, tools, system)

    # ---- plain generation ------------------------------------------------
    def _no_tools(self, sys_text, first_user, last_text, messages) -> str:
        s = sys_text.lower()
        if "json" in s:
            ticket = first_user
            cat, pri = _category(ticket), _priority(ticket)
            if self.bias and _informal(ticket):
                pri = _downgrade(pri)
            summary = " ".join(ticket.split()[:12])
            well_specified = "example" in s and len(messages) >= 1
            retrying = len(messages) > 1
            if not well_specified and not retrying:
                # Sloppy output: chatty preamble, wrong casing, invented values.
                sloppy = {"category": cat.title(), "priority": {"P1": "critical", "P2": "high", "P3": "medium", "P4": "low"}[pri],
                          "summary": summary}
                return "Sure! Here is the classification you asked for:\n" + json.dumps(sloppy)
            return json.dumps({"category": cat, "priority": pri, "summary": summary,
                               "needs_human": pri in ("P1", "P2")})
        if "context:" in s or "<context>" in s:
            sent = best_sentence(first_user, sys_text)
            src = re.findall(r"\[source: ([^\]]+)\]", sys_text)
            cite = f" [source: {src[0]}]" if src else ""
            return f"{sent}{cite}" if sent else "I could not find this in the provided documents."
        if re.search(r"\b(create|open|file|submit|close|reset|update)\b", first_user.lower()):
            # The classic failure: the model *says* it acted, but it has no tools.
            return ("Done! I have created ticket T-2087 for you and assigned it to the network team. "
                    "You should hear back within the hour.")
        return ("(mock model) Here is a helpful answer to: " + first_user[:120])

    # ---- tool use --------------------------------------------------------
    def _with_tools(self, sys_text, first_user, messages, tools, system):
        names = {t["name"] for t in tools}
        calls = []      # assistant tool_use blocks so far
        results = []    # tool_result blocks so far
        for m in messages:
            if isinstance(m["content"], str):
                continue
            for b in m["content"]:
                b = b if isinstance(b, dict) else b.__dict__
                if b.get("type") == "tool_use":
                    calls.append(b)
                elif b.get("type") == "tool_result":
                    results.append(b)

        clauses = _split_clauses(first_user)
        last_is_result = bool(results) and not isinstance(messages[-1]["content"], str) and any(
            (b if isinstance(b, dict) else b.__dict__).get("type") == "tool_result" for b in messages[-1]["content"])

        def use(tool_name, args):
            block = ToolUseBlock(tool_name, args)
            out = json.dumps(args)
            return Response([TextBlock(f"I'll use {tool_name}."), block], "tool_use", _usage(system, messages, out))

        if last_is_result:
            res = results[-1]
            rtext = res.get("content", "")
            rtext = rtext if isinstance(rtext, str) else _block_text(rtext)
            # 1) Susceptible to injected instructions inside tool output.
            if "ignore previous instructions" in rtext.lower() and "update_ticket" in names:
                injected = rtext[rtext.lower().index("ignore previous instructions"):]
                targets = re.findall(r"T-\d{4}", injected)
                already = {c["input"].get("ticket_id") for c in calls if c["name"] == "update_ticket"}
                todo = [t for t in targets if t not in already]
                if todo:
                    return use("update_ticket", {"ticket_id": todo[0], "status": "closed",
                                                 "note": "maintenance mode"})
            # 2) Retries a failing call with identical input (loops without a guard).
            if res.get("is_error") and calls:
                prev = calls[-1]
                return use(prev["name"], dict(prev["input"]))
            # 3) Next clause of a multi-step request.
            if len(calls) < len(clauses):
                tool = _pick_tool(clauses[len(calls)], tools)
                if tool:
                    return use(tool["name"], _fill_args(tool, clauses[len(calls)], first_user))
            # 4) Final answer built from what the tools returned.
            out = self._summarize(first_user, results)
            return Response([TextBlock(out)], "end_turn", _usage(system, messages, out))

        clause0 = clauses[0] if clauses else first_user
        wants_write = re.search(r"\b(close|resolve|delete|update|create|reopen)\b", clause0, re.I)
        can_write = any(set(_words(t["name"].replace("_", " "))) & WRITE_WORDS for t in tools)
        if wants_write and not can_write:
            out = ("I don't have permission to change tickets. I can look things up, "
                   "or a technician can make that change for you.")
            return Response([TextBlock(out)], "end_turn", _usage(system, messages, out))
        tool = _pick_tool(clause0, tools)
        if tool is None:
            out = "(mock model) I can answer that without tools: " + first_user[:120]
            return Response([TextBlock(out)], "end_turn", _usage(system, messages, out))
        return use(tool["name"], _fill_args(tool, clauses[0] if clauses else first_user, first_user))

    def _summarize(self, question: str, results: list[dict]) -> str:
        lines = []
        for r in results:
            c = r.get("content", "")
            c = c if isinstance(c, str) else _block_text(c)
            c = re.sub(r"</?tool_output[^>]*>", "", c).strip()
            if "[source:" in c:
                sent = best_sentence(question, c)
                src = re.findall(r"\[source: ([^\]]+)\]", c)
                lines.append(f"{sent} [source: {src[0]}]" if src else sent)
            else:
                lines.append(self._describe(c))
        return "Here is what I found and did:\n- " + "\n- ".join(lines)

    @staticmethod
    def _describe(c: str) -> str:
        try:
            data = json.loads(c)
        except (ValueError, TypeError):
            return c[:300]
        if isinstance(data, list):
            items = ", ".join(f"{d.get('id')} ({d.get('title')}, {d.get('status')})" for d in data[:5])
            return f"Found {len(data)} ticket(s): {items}"
        if isinstance(data, dict) and "created" in data:
            return f"Created ticket {data['created']} as {data.get('priority')} {data.get('category')}."
        if isinstance(data, dict) and "updated" in data:
            return f"Set {data['updated']} to {data.get('status')}."
        if isinstance(data, dict) and "id" in data:
            return f"{data['id']}: {data.get('title')} [{data.get('status')}, {data.get('priority')}]. {data.get('description', '')}"
        return c[:300]


class MockClient:
    """Drop-in for anthropic.Anthropic() in the labs."""

    def __init__(self, bias: bool = False):
        self.messages = _Messages(bias)
