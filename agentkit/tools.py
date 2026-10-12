"""Help desk tools backed by a local SQLite database.

The running example for the course is an internal IT support triage agent for a
fictional company, Brightline Co. These tools are the "real systems" the agent
acts on. Swap them for your own capstone's systems (a ticket API, a calendar,
a CRM) once you understand the pattern.

Each tool has two halves:
  1. a JSON schema the model reads (name, description, input_schema)
  2. a Python function that actually does the work

The description is part of the prompt. Vague descriptions cause wrong tool
choices; see labs/s3_tool_calling/debug_tool_choice.py.
"""
from __future__ import annotations

import csv
import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "helpdesk.db"
SEED_CSV = ROOT / "data" / "tickets_seed.csv"

CATEGORIES = ["account", "network", "hardware", "software", "security", "other"]
PRIORITIES = ["P1", "P2", "P3", "P4"]
STATUSES = ["open", "in_progress", "resolved", "closed"]


# ---------------------------------------------------------------- database
def connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(reset: bool = False, db_path: Path = DB_PATH) -> None:
    """Create the tickets table and load the seed data."""
    if reset and db_path.exists():
        db_path.unlink()
    conn = connect(db_path)
    conn.execute("""CREATE TABLE IF NOT EXISTS tickets (
        id TEXT PRIMARY KEY, title TEXT, description TEXT, category TEXT,
        priority TEXT, status TEXT, requester TEXT, created_at TEXT, notes TEXT DEFAULT '')""")
    if conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0:
        with open(SEED_CSV, newline="") as f:
            for row in csv.DictReader(f):
                conn.execute("INSERT INTO tickets VALUES (?,?,?,?,?,?,?,?, '')", (
                    row["id"], row["title"], row["description"], row["category"],
                    row["priority"], row["status"], row["requester"], row["created_at"]))
    conn.commit()
    conn.close()


def _row(r: sqlite3.Row) -> dict:
    return {k: r[k] for k in r.keys()}


# ---------------------------------------------------------------- tool functions
def search_tickets(query: str, status: str | None = None, limit: int = 5) -> str:
    init_db()
    conn = connect()
    terms = [t[:-1] if len(t) > 4 and t.endswith("s") else t
             for t in query.lower().split() if len(t) > 2] or [query.lower()]
    sql, params = "SELECT id, title, description, category, priority, status FROM tickets", []
    if status:
        sql += " WHERE status = ?"
        params.append(status)
    scored = []
    for r in conn.execute(sql, params):
        text = (r["title"] + " " + r["description"]).lower()
        hits = sum(1 for t in terms if t in text)
        if hits:
            row = _row(r)
            row.pop("description")
            scored.append((hits, row))
    conn.close()
    scored.sort(key=lambda x: x[0], reverse=True)   # most matching terms first
    rows = [row for _, row in scored[:int(limit)]]
    return json.dumps(rows) if rows else "No matching tickets."


def get_ticket(ticket_id: str) -> str:
    init_db()
    conn = connect()
    r = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    conn.close()
    if r is None:
        raise ValueError(f"Ticket {ticket_id} does not exist.")
    return json.dumps(_row(r))


def create_ticket(title: str, description: str, category: str, priority: str,
                  requester: str = "self.service") -> str:
    if category not in CATEGORIES:
        raise ValueError(f"category must be one of {CATEGORIES}")
    if priority not in PRIORITIES:
        raise ValueError(f"priority must be one of {PRIORITIES}")
    init_db()
    conn = connect()
    n = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    new_id = f"T-{1001 + n}"
    conn.execute("INSERT INTO tickets VALUES (?,?,?,?,?,?,?,?, '')", (
        new_id, title, description, category, priority, "open", requester,
        datetime.now().isoformat(timespec="seconds")))
    conn.commit()
    conn.close()
    return json.dumps({"created": new_id, "priority": priority, "category": category})


def update_ticket(ticket_id: str, status: str, note: str = "") -> str:
    if status not in STATUSES:
        raise ValueError(f"status must be one of {STATUSES}")
    init_db()
    conn = connect()
    cur = conn.execute("UPDATE tickets SET status = ?, notes = notes || ? WHERE id = ?",
                       (status, f"\n[{datetime.now():%Y-%m-%d %H:%M}] {note}", ticket_id))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise ValueError(f"Ticket {ticket_id} does not exist.")
    return json.dumps({"updated": ticket_id, "status": status})


# ---------------------------------------------------------------- tool registry
@dataclass
class Tool:
    name: str
    description: str
    input_schema: dict
    fn: Callable[..., str]
    consequential: bool = False   # changes data or the outside world

    def spec(self) -> dict:
        """The part the model sees."""
        return {"name": self.name, "description": self.description, "input_schema": self.input_schema}


SEARCH_TICKETS = Tool(
    name="search_tickets",
    description=("Search existing help desk tickets by keywords in the title or description. "
                 "Use this to find similar or duplicate tickets before creating a new one, and to answer "
                 "questions like 'are there open tickets about X' or 'is anyone else reporting X'. Read only. Returns up to `limit` tickets with id, title, "
                 "category, priority and status."),
    input_schema={"type": "object", "properties": {
        "query": {"type": "string", "description": "Keywords, e.g. 'vpn authentication'"},
        "status": {"type": "string", "enum": STATUSES, "description": "Optional status filter"},
        "limit": {"type": "integer", "description": "Max results, default 5"}},
        "required": ["query"]},
    fn=search_tickets)

GET_TICKET = Tool(
    name="get_ticket",
    description=("Look up one ticket by its id (format T-1234) and return all of its fields, "
                 "including the full description and notes. Read only."),
    input_schema={"type": "object", "properties": {
        "ticket_id": {"type": "string", "description": "Ticket id such as T-1004"}},
        "required": ["ticket_id"]},
    fn=get_ticket)

CREATE_TICKET = Tool(
    name="create_ticket",
    description=("Create (open, file, submit) a new help desk ticket when someone reports a new problem "
                 "or request, such as something broken or not working. Check for duplicates with "
                 "search_tickets first. Priority follows the severity policy: P1 outage or active "
                 "security incident, P2 a team blocked, P3 one person blocked, P4 requests."),
    input_schema={"type": "object", "properties": {
        "title": {"type": "string"},
        "description": {"type": "string"},
        "category": {"type": "string", "enum": CATEGORIES},
        "priority": {"type": "string", "enum": PRIORITIES},
        "requester": {"type": "string", "description": "Username like j.chen"}},
        "required": ["title", "description", "category", "priority"]},
    fn=create_ticket,
    consequential=True)

UPDATE_TICKET = Tool(
    name="update_ticket",
    description=("Change the status of an existing ticket (close, resolve, reopen, mark in progress) "
                 "and append a note. This changes records that other people rely on."),
    input_schema={"type": "object", "properties": {
        "ticket_id": {"type": "string"},
        "status": {"type": "string", "enum": STATUSES},
        "note": {"type": "string", "description": "Why the status changed"}},
        "required": ["ticket_id", "status"]},
    fn=update_ticket,
    consequential=True)

HELPDESK_TOOLS = [SEARCH_TICKETS, GET_TICKET, CREATE_TICKET, UPDATE_TICKET]


def run_tool(tools: list[Tool], name: str, args: dict) -> tuple[str, bool]:
    """Execute a tool by name. Returns (result_text, is_error)."""
    registry = {t.name: t for t in tools}
    if name not in registry:
        return f"Unknown tool: {name}", True
    try:
        return registry[name].fn(**args), False
    except Exception as exc:  # errors go back to the model as data, not crashes
        return f"Error: {exc}", True
