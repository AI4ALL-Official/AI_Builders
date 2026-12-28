# Session 3: Tool Calling and Agentic Workflows

## In-class lab

### Part 1: Read and run the loop (15 min)
```bash
python labs/s3_tool_calling/lab_tool_agent.py
python labs/s3_tool_calling/lab_tool_agent.py "Look up ticket T-1004 then close it"
```
The whole agent is one loop in `lab_tool_agent.py`: send messages plus tool
descriptions, run any tool the model asks for, send the results back, and stop
when the model answers in text or the step limit hits.

1. Label steps (1) to (4) in your own words.
2. Add `GET_TICKET` to `TOOLS`. Rerun the second example. What changed?
3. Set `MAX_STEPS = 1` and run a two-step request. Is stopping early worse than looping forever?

### Part 2: Debug wrong tool choices and loops (15 min)
```bash
python labs/s3_tool_calling/debug_tool_choice.py
```
Part A runs the same requests against two tool sets that call the same
functions; only names and descriptions differ. Part B shows a model retrying a
failing call and the loop guard stopping it.

Discuss: what makes a tool description good? (What it does, when to use it,
when not to, what it returns, whether it changes data.)

### Part 3: Guided build, two working tools on your capstone (25 min)

## Agentic tool task: add two tools to your capstone
In your capstone repo, prompt your AI coding tool:

> Read AGENTS.md. Add a tool calling loop to src/agent.py modeled on this
> pattern: <paste the run() function from lab_tool_agent.py>. Then add a second
> tool to src/tools.py that takes an action (writes to the fake data file). Mark
> it in CONSEQUENTIAL_TOOLS. Write tests that call each tool function directly.
> Use a MAX_STEPS stopping condition. Show me a plan first.

**Acceptance checks:**
- One request makes the agent call a tool and use the result (the checkpoint demo)
- Each tool description says what it does, when to use it, and whether it changes data
- A test proves the action tool really changes the data
- The loop cannot run forever

**Running on the mock model?** It picks tools by matching words in your request to
tool names and descriptions, so use words that appear in them. For exact tests, script
it: see the top of `src/mock_llm.py`.

**Constraints discussion:** if your laptop blocks installs or your company
blocks the API, run in mock mode, use a personal machine with fake data, or
pair with someone who has access. Write down the constraint and include it in your
write-up.

## Between sessions (about 2 hours)
- [ ] Extend the agent with at least one more tool
- [ ] Fill in `unexpected_behavior_log.md` with three cases where the agent did something you did not expect
