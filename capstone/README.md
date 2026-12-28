# Capstone Project

Each learner builds an individual agent for a real problem from their own work,
or a realistic stand-in from `public_scenarios.md`. It is built step by step
across the sessions, so nothing is left to a final push.

## Milestones
| Session | Milestone |
|---|---|
| 1 | Problem statement (who the user is, what the agent is trusted to do) |
| 2 | Repository scaffold committed, prompt log started |
| 3 | Two working tools, one end-to-end agent action |
| 4 | Retrieval over a relevant document set, bias probe recorded |
| 5 | Guardrails, audit log, human approval step, vetting memo |
| 6 | Write-up draft, demo rehearsed, readiness check passing |
| 7 | Deployed so someone else can use it, five-minute demo, final submission |

## What to submit
- A working agent with at least two tools and a grounded retrieval step
- Guardrails, logging, and a defined human review point
- A one-page write-up: problem, design decisions, risks, business value (`labs/s6_finalize/writeup_template.md`)
- A five-minute demo (live or recorded)

**No API key needed.** The scaffold includes a mock model, and a capstone that runs
on it is a complete submission. Say in the write-up which one you used. The mock
follows rules, so a bias probe run on it tests your own code, not a real model's
judgment. Note that limit in your bias probe log.

## How to submit
Submit your capstone as a **private** GitHub repository with the instructors added as
collaborators (Settings, then Collaborators), and share the link. You may make it
public afterward, for example for a portfolio, once you have checked that the commit
history has no keys or secrets, the repo has no real customer, patient, or employee
data, and your employer is OK with it.

## Rubric (each dimension scored 1 to 4)

| Dimension | 1 Beginning | 2 Developing | 3 Proficient | 4 Exemplary |
|---|---|---|---|---|
| **Does it work?** | Does not run end to end | Runs for the happy path only | Handles realistic requests and common errors; tests pass | Handles edge cases gracefully; stops and escalates when it should |
| **Grounded and appropriately constrained** | Answers from the model's memory | Retrieval exists but answers do not cite it | Answers cite sources; says when it does not know; tools are scoped | Retrieval quality is measured; permissions are as narrow as they can be |
| **Responsible AI thinking is real, not decorative** | No controls | Controls exist but are untested | Guardrails, approval step, and audit log are tested; bias probe done | Red team findings addressed; vetting memo is specific; residual risks named honestly |
| **Can explain its value outside the team** | Describes the model, not the problem | Describes the problem but not the value | Clear problem, user, and value estimate | Value is measurable, and the ask for next steps is concrete |

## Demo day format
Demos run in parallel rooms of up to eight people. Each person gets 7 minutes: 5 to
present, 2 for questions, feedback, and changeover. Have your backup recording open
before your turn.

## Peer feedback form (demo day)
For each demo, write one line for each:
- One thing that worked well
- One question I still have
- One risk I would want addressed before my team used it
