"""Append-only JSONL audit trail.

One line per event, so a reviewer can answer: who asked for what, what the
agent saw, which tools it called with which inputs, what a human approved, and
what it finally said. Usage reports in session 7 are built from this file.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LOG = ROOT / "logs" / "audit.jsonl"


class AuditLog:
    def __init__(self, path: Path = DEFAULT_LOG, user: str = "unknown", agent: str = "helpdesk-agent"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.run_id = uuid.uuid4().hex[:12]
        self.user = user
        self.agent = agent

    def new_run(self) -> str:
        self.run_id = uuid.uuid4().hex[:12]
        return self.run_id

    def log(self, event: str, **data) -> None:
        record = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  "run_id": self.run_id, "agent": self.agent, "user": self.user,
                  "event": event, **data}
        with self.path.open("a") as f:
            f.write(json.dumps(record, default=str) + "\n")


def read_log(path: Path = DEFAULT_LOG) -> list[dict]:
    if not Path(path).exists():
        return []
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
