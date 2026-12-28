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
- With no key, `src/llm.py` returns the mock in `src/mock_llm.py`. Tests must run on the mock and never call a real model.
- Tests with pytest. Run `pytest -q` before saying a change is done.

## Rules
- Do not add new dependencies without asking first.
- Never put API keys, tokens, or real customer data in code, tests, or fixtures. Use `.env` (it is git-ignored).
- The model key is `AGENT_API_KEY`. Never rename it to `ANTHROPIC_API_KEY` or export a key in the shell.
- Every tool function needs a docstring, type hints, and a test.
- Tools that change data must be listed in `CONSEQUENTIAL_TOOLS` in `src/tools.py`.
- Keep functions under about 40 lines. Prefer simple, readable code.
- When unsure about a requirement, stop and ask instead of guessing.

## Done means
- Tests pass.
- README "How to run" still works from a fresh clone.
- PROMPT_LOG.md has an entry for any prompt that changed agent behavior.
