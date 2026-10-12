# Session 1: What Agents Are Good For

## In-class lab (guided activity, about 30 minutes)

### Part 1: Text vs action (10 min, instructor demo then learners run it)
```bash
python labs/s1_agents/text_vs_action.py
```
The same request goes to a model with no tools and to an agent with a
`create_ticket` tool. Watch the ticket count in the database.

Discuss:
1. The text-only model may say "Done, I created your ticket." What actually happened?
2. How would an end user tell the difference between a claimed action and a real one?
3. Where else in your work does a system report success without proof?

### Part 2: Score three problems against the fit rubric (20 min, pairs)
```bash
python labs/s1_agents/fit_rubric.py
```
1. Read the three candidates in `candidate_problems.json`. Change any score you disagree with and rerun.
2. Add your own capstone idea as a fourth entry (or use `--interactive`).
3. For your idea, write down the weakest two criteria and one design change that would raise each.

Red flags matter more than the total. One serious red flag can rule a problem out.

## Agentic tool task: set up and get oriented
Install the AI coding tool your organization allows (Claude Code, Cursor, GitHub
Copilot agent mode, or similar). Open this repo in it and give it this prompt:

> Explain this repository to me as a new team member. What does agentkit/loop.py
> do, step by step? Which tools can the help desk agent call, and which of them
> change data? Do not edit any files.

**Check its work:** open `agentkit/tools.py` and confirm the tool list and which
tools are marked `consequential=True`. Did the assistant get anything wrong?
Note it in your prompt log (session 2 template).

## Between sessions (about 2 hours)
- [ ] Development environment and AI coding tool working; `pytest -q` passes
- [ ] Capstone problem statement written using `problem_statement_template.md`
- [ ] Optional pre-work if rusty on data handling: pandas primer and the Kaggle walkthrough
