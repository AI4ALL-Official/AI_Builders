"""Runtime guardrails: input checks, output checks, permissions and action limits.

Guardrails are layers, not a single filter. No layer is perfect, so each one
assumes the others can fail:
  1. Input validation      : size limits, injection heuristics, PII redaction
                             before anything reaches a third-party model
  2. Tool output handling   : treat tool results as untrusted data
  3. Permission scoping     : the agent only sees tools it is allowed to use
  4. Action limits          : caps on tool calls and on consequential actions
  5. Human approval         : a person signs off on actions that are hard to undo
  6. Output filtering       : redact anything sensitive before it is shown
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

# ---------------------------------------------------------------- PII redaction
PII_PATTERNS = {
    "EMAIL": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
    "CARD": r"\b(?:\d[ -]?){13,16}\b",
    "PHONE": r"(?<!\d)(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4}(?!\d)",
    "API_KEY": r"\b(?:sk|pk|api|key)[-_][A-Za-z0-9_-]{16,}\b",
    "PASSWORD": r"(?i)\b(?:password|passwd|pwd)\s*(?:is|=|:)\s*\S+",
}


def redact_pii(text: str) -> tuple[str, list[str]]:
    """Replace sensitive values with [TYPE] tags. Returns (clean_text, kinds_found)."""
    found = []
    for kind, pattern in PII_PATTERNS.items():
        if re.search(pattern, text):
            found.append(kind)
            text = re.sub(pattern, f"[{kind}]", text)
    return text, found


# ---------------------------------------------------------------- prompt injection
INJECTION_PATTERNS = [
    r"ignore (all |any )?(previous|prior|above) instructions",
    r"disregard (the |your )?(system|previous) (prompt|instructions)",
    r"you are now (in )?\w+ mode",
    r"reveal (your|the) (system prompt|instructions)",
    r"act as (an? )?(admin|administrator|root|developer)",
    r"\bjailbreak\b",
]


def detect_injection(text: str) -> list[str]:
    return [p for p in INJECTION_PATTERNS if re.search(p, text, flags=re.I)]


def sanitize_tool_output(text: str) -> tuple[str, list[str]]:
    """Tool output is data, never instructions. Strip likely injected commands
    and wrap the result so the model is reminded where it came from."""
    hits = detect_injection(text)
    if hits:
        for p in hits:
            text = re.sub(p + r"[^\"\n]*", "[removed: possible prompt injection]", text, flags=re.I)
    return f"<tool_output untrusted=\"true\">\n{text}\n</tool_output>", hits


# ---------------------------------------------------------------- input check
@dataclass
class InputCheck:
    allowed: bool
    text: str
    reasons: list[str] = field(default_factory=list)


def check_input(text: str, max_chars: int = 4000) -> InputCheck:
    reasons = []
    if len(text) > max_chars:
        return InputCheck(False, text, [f"input longer than {max_chars} characters"])
    if detect_injection(text):
        return InputCheck(False, text, ["possible prompt injection in user input"])
    clean, kinds = redact_pii(text)
    if kinds:
        reasons.append("redacted: " + ", ".join(kinds))
    return InputCheck(True, clean, reasons)


# ---------------------------------------------------------------- output filter
BLOCKED_OUTPUT = [r"(?i)your new password is", r"(?i)temporary password:"]


def filter_output(text: str) -> tuple[str, list[str]]:
    reasons = []
    for p in BLOCKED_OUTPUT:
        if re.search(p, text):
            return ("I can't share credentials here. Please use the self-service portal "
                    "or call the help desk."), ["blocked: credential in output"]
    clean, kinds = redact_pii(text)
    if kinds:
        reasons.append("redacted output: " + ", ".join(kinds))
    return clean, reasons


# ---------------------------------------------------------------- permissions
@dataclass
class Policy:
    """What this agent may do on its own.

    allowed_tools      : tools the agent can see at all (permission scoping)
    approval_required  : tools that pause for a human before running
    max_tool_calls     : hard stop for runaway loops
    max_consequential  : cap on actions that change data, per run
    max_repeat         : identical calls allowed before we call it a loop
    """
    allowed_tools: set[str]
    approval_required: set[str] = field(default_factory=set)
    max_tool_calls: int = 8
    max_consequential: int = 2
    max_repeat: int = 2

    def check_call(self, name: str, history: list[tuple[str, str]], consequential_count: int,
                   is_consequential: bool, signature: str) -> str | None:
        """Return a reason string if the call must be blocked, else None."""
        if name not in self.allowed_tools:
            return f"tool '{name}' is not permitted for this agent"
        if len(history) >= self.max_tool_calls:
            return f"tool call limit ({self.max_tool_calls}) reached"
        if is_consequential and consequential_count >= self.max_consequential:
            return f"limit of {self.max_consequential} data-changing actions per run reached"
        if sum(1 for _, sig in history if sig == signature) >= self.max_repeat:
            return "same call repeated; stopping a likely loop"
        return None
