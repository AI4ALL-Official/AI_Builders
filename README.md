<img src="assets/ai4all-logo.png" alt="AI4ALL logo" width="204">

# AI4ALL Elevate: Labs and Projects

Hands-on material for the seven-session AI4ALL Elevate pilot. Session slide decks
are in `powerpoints/` and the rest of this repository holds everything learners
run, build, and submit.

## The running example

Every lab builds on one agent: an internal IT help desk triage agent for a
fictional company, Brightline Co. It searches and creates tickets in a local
SQLite database, answers policy questions from a small knowledge base, and
asks a human before changing records. Learners follow the pattern in class,
then apply the same steps to their own capstone between sessions.

## Setup (pre-work, about 20 minutes)

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # optional: add AGENT_API_KEY; blank = mock mode
python labs/s1_agents/text_vs_action.py
pytest -q                          # instructor check: everything should pass
```

**No API key, or a locked-down laptop?** Every lab, and your capstone (if desired), runs in *mock mode* with no
key and no network. The mock (`agentkit/mock_llm.py`) is a rule-based stand-in
that returns responses in the same shape as the real API and reproduces common
failure modes on purpose. It follows fixed rules and is meant for teaching only. Use
the real API whenever you can, and say which one you used when you report results.

**A subscription is not an API key.** Your AI coding tool signs in with its own
account (Claude Code works with Claude Pro). An API key is separate, billed by
use, and optional here. If you add one:
- Put it in `.env` as `AGENT_API_KEY`. Do not `export` it or add it to your shell profile.
- Do not call it `ANTHROPIC_API_KEY`. Claude Code picks up that name and bills the
  key instead of using your subscription. To check for a leftover one, run
  `echo $ANTHROPIC_API_KEY` (PowerShell: `echo $env:ANTHROPIC_API_KEY`); it should print nothing.
- Set a low spend limit on the key before you use it.

## GitHub in this course

You work in two repositories:

1. **This course repo.** Clone it and run `pytest -q` to check your setup. You do
   not push to it.
2. **Your capstone repo.** Create it in session 2 from
   `labs/s2_ai_coding/capstone_scaffold/`. Commit each step that works and push at
   least weekly.

**Private by default.** Create the capstone repo as private and add the
instructor GitHub accounts as collaborators (Settings, then Collaborators). The
usernames are shared in class. You submit by sharing the repo link.

**Public is optional.** You may make your repo public, for example for a
portfolio. Before you do, check:
- No keys or secrets anywhere in the commit history. Making a repo public
  exposes every past commit, so a key you deleted later is still visible.
- No real customer, patient, or employee data.
- Your employer is OK with it.

Keys belong in `.env`, which is git-ignored. Never put them in code, a commit,
or a chat with an AI tool.

## Map of the course

| Session | Theme | In-class lab | Agentic tool task | Learner leaves with |
|---|---|---|---|---|
| 1 | What agents are good for | `s1_agents/text_vs_action.py`, `fit_rubric.py` | Set up an AI coding tool; have it explain this repo | Capstone problem statement |
| 2 | Building with AI coding tools | `s2_ai_coding/structured_output.py`, `code_review/` | Scaffold the capstone repo from `capstone_scaffold/` | Committed scaffold, prompt log |
| 3 | Tool calling and agentic workflows | `s3_tool_calling/lab_tool_agent.py`, `debug_tool_choice.py` | Build two tools for the capstone with tests | One end-to-end agent action |
| 4 | Grounding agents in real data | `s4_grounding/` retrieval, eval, grounded agent, bias probe | Add retrieval over your own documents | Grounded agent, bias probe log |
| 5 | Guardrails, audits, human oversight | `s5_guardrails/safe_agent.py`, `test_guardrails.py` | Add guardrails, audit log, approval step | Vetting memo, controls in place |
| 6 | Finalize project, answer questions | `s6_finalize/readiness_check.py` | Have the tool review your repo against the rubric | Write-up draft, demo script |
| 7 | Shipping and showcase | `s7_shipping/app.py`, `usage_report.py` | Deploy and share access | Deployed agent, demo, submission |

Each `labs/sN_*/README.md` has the step-by-step lab, the agentic tool task with
example prompts and acceptance checks, and the between-session assignment.

## Folder layout

```
agentkit/            shared library: model client, mock model, tools, retrieval, guardrails, audit, agent loop
data/kb/             knowledge base documents (fictional IT policies)
data/tickets_seed.csv seed tickets, including one with a hidden prompt injection (T-1018)
labs/                one folder per session
assets/              AI4ALL logo
capstone/            requirements, rubric, public scenarios, templates
powerpoints/         session slide decks, one per session
instructor/          setup checklist and case study sources (answer keys are shared privately)
tests/               smoke tests: every lab runs in mock mode
```

## Using a different model provider

All model calls go through `agentkit/llm.py:get_client()`. To use another
provider, write a small adapter that exposes `client.messages.create(...)` and
returns objects with `.content`, `.stop_reason`, and `.usage`. Many AI coding
tools can write that adapter for you; it makes a good stretch task in session 3.
