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
cp .env.example .env        # add your key, or set AGENT_MOCK=1
python -m src.agent "your request here"
pytest -q
```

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
