# Session 2: Building with AI Coding Tools

## In-class lab

### Part 1: Prompt engineering for structured output (15 min)
```bash
python labs/s2_ai_coding/structured_output.py
python labs/s2_ai_coding/structured_output.py "pls help my laptop wont turn on"
```
A weak prompt and a strong prompt classify the same ticket. The strong prompt
uses role, explicit format, allowed values, definitions, and two examples. The
code then validates the output with a schema, retries once with the error, and
applies rules the model cannot override.

Try:
1. Delete the two examples from `STRONG_PROMPT`. What changes?
2. Add a rule to `apply_rules()`: any ticket mentioning a lost or stolen device becomes `security`.
3. Why is a code rule safer than writing "always classify lost devices as security" in the prompt?

### Part 2: Review AI-generated code like a pull request (15 min)
`code_review/ai_generated_triage.py` was "written by an assistant". It looks clean and runs.
1. Read it first, without running anything. Write down every problem you find.
2. Then run the tests: `pytest labs/s2_ai_coding/code_review -q`
3. Compare: which problems did the tests catch? Which did only your review catch?

### Part 3: Guided build, scaffold your capstone (25 min, see task below)

## Agentic tool task: scaffold the capstone repository
Copy `capstone_scaffold/` to a new folder outside this repo and `git init`.
Create a new **private** repository on GitHub, push to it, and add the instructor
accounts as collaborators (see "GitHub in this course" in the top-level README).
Then open the folder in your AI coding tool. Edit `AGENTS.md` with your project description
first. Then give it a prompt like:

> Read AGENTS.md and README.md. My capstone is: <one paragraph from your problem
> statement>. Plan first: list the files you would create or change and why, and
> wait for my OK. After I approve, replace the example tool in src/tools.py with
> one read-only tool for my problem, using fake data in a JSON file under data/.
> Add a test for it. Run pytest and show me the result.

The scaffold runs with no API key: `python -m src.agent "hello"` uses the mock model
in `src/mock_llm.py`.

Prompting techniques to practice (from the session):
- Give context (the rules file), be specific about inputs and outputs, include an example.
- Ask for a plan before code on anything bigger than one function.
- Constrain: "do not add dependencies", "do not touch files outside src/".
- Iterate in small steps and commit after each one that works.

**Acceptance checks:** `pytest -q` passes; the new tool has a docstring and a
specific description; no secrets in the repo; you can explain every line it wrote.

## Between sessions (about 2 hours)
- [ ] Finish the scaffold and commit it
- [ ] Keep `PROMPT_LOG.md` (in the scaffold): at least 3 prompts that worked and 3 that failed, with what you changed. Bring it to session 3
- [ ] Identify the first agent capability you will implement (from the checkpoint)
