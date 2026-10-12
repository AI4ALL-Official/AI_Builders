# Answer key: session 2 code review exercise

File: `labs/s2_ai_coding/code_review/ai_generated_triage.py`

| # | Problem | Caught by tests? | Fix |
|---|---|---|---|
| 1 | `sort_queue` uses `reverse=True`, so P4 comes first | Yes | Sort by `PRIORITY_ORDER.index(t["priority"])`, no reverse |
| 2 | `first_response_deadline` uses `timedelta(hours=minutes)`, so P2 is 60 hours | Yes | `timedelta(minutes=minutes)`; also note it ignores business hours, which the policy uses for P3 and P4 |
| 3 | `is_duplicate` is case-sensitive and only checks if new title is a substring | Yes | Normalize case and compare keyword overlap or use search |
| 4 | `extract_asset_tag` regex `BL-\d{4}` truncates five-digit tags (BL-4482 instead of BL-44821) | Yes | `BL-\d{5}` or `BL-\d+` with a word boundary |
| 5 | `guess_priority` matches "down" inside "download" | Yes | Word boundaries: `re.search(r"\bdown\b", text)` |
| 6 | Hard-coded API token in source | No | Read from environment; rotate the leaked token |
| 7 | `add_note(..., notes=[])` mutable default: notes leak across calls and tickets | No | `notes=None` then `notes = notes or []` |
| 8 | `escalate` swallows every exception and returns False: a failed page for a P1 is silent | No | Catch specific exceptions, log, and alert; never fail silently on P1 |
| 9 | `escalate` ignores the HTTP response status | No | `resp.raise_for_status()` and handle failures |
| 10 | Docstring claims SLA comes from policy, but P3 and P4 are business-hour targets in the policy | No | Discuss: the code follows the prompt but misses the policy, so the prompt needed more detail |

Discussion prompts:
- The five tests catch problems 1 to 5. No test here would ever find 6 to 10.
- Which of these would an AI reviewer catch? Try it: ask your coding tool to review the file.
- Problem 10 comes from the prompt: the assistant did what it was asked.
