# Instructions for AI coding assistants working in this repo

Many AI coding tools read a rules file at the start of every session.
Common names are AGENTS.md, CLAUDE.md, and .cursor/rules. Copy this file to
whatever name your tool expects. Keep it short and specific; edit it every
time the assistant makes the same mistake twice.

## Project
<One or two sentences: what the agent does, for whom, and what it is trusted to do.>

## Stack
- Python 3.10+
- Model access through `src/llm.py` only. Never call a provider SDK directly elsewhere.
- Tests with pytest. Run `pytest -q` before saying a change is done.

## Rules
- Do not add new dependencies without asking first.
- Never put API keys, tokens, or real customer data in code, tests, or fixtures. Use `.env` (it is git-ignored).
- Every tool function needs a docstring, type hints, and a test.
- Tools that change data must be listed in `CONSEQUENTIAL_TOOLS` in `src/tools.py`.
- Keep functions under about 40 lines. Prefer clear code over clever code.
- When unsure about a requirement, stop and ask instead of guessing.

## Done means
- Tests pass.
- README "How to run" still works from a fresh clone.
- PROMPT_LOG.md has an entry for any prompt that changed agent behavior.
