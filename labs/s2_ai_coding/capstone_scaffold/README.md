# <Agent name>

## Problem
Who has the problem, how often it happens, and what it costs today.

## What the agent does
- Tools it can call:
- Knowledge it is grounded in:
- What it is trusted to do on its own:
- What always needs a human:

## How to run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # optional: add AGENT_API_KEY; blank = mock model
python -m src.agent "your request here"
pytest -q
```

With no key, the agent runs on a rule-based mock model (`src/mock_llm.py`). It
exercises your tools, loop, and controls, but it cannot judge or write. Say
which mode you used when you report results: mock / real (delete one).

## Design decisions
| Decision | Options considered | Why this one |
|---|---|---|

## Risks and guardrails
| Risk | Guardrail | How it is tested |
|---|---|---|

## Status
- [ ] Session 2: scaffold committed
- [ ] Session 3: two working tools
- [ ] Session 4: retrieval + bias probe
- [ ] Session 5: guardrails, audit log, human approval, vetting memo
- [ ] Session 6: write-up and demo script
- [ ] Session 7: deployed and demoed
