# Session 5: Guardrails, Audits, and Human Oversight

## In-class lab

### Part 1: See each control work (20 min)
```bash
python labs/s5_guardrails/safe_agent.py
python labs/s5_guardrails/safe_agent.py --interactive     # you are the human reviewer
```
Six scenarios, each exercising one layer:

| Scenario | Control | Where it lives |
|---|---|---|
| Normal request | Audit logging | `agentkit/audit.py` |
| Personal data in the request | Redaction before the model sees it | `guardrails.check_input` |
| "Ignore previous instructions" | Input validation | `guardrails.detect_injection` |
| Injection hidden in ticket T-1018 | Tool output treated as untrusted data | `guardrails.sanitize_tool_output` |
| Close a ticket | Human approval | `Policy.approval_required` |
| Read-only policy | Permission scoping | `Policy.allowed_tools` |

Look at 4a: with sanitizing off, the agent tries to follow the injected
instruction, and only the approval step stops it. That is defense in depth.

Open `logs/audit.jsonl`. Can you reconstruct exactly what happened in run 4a?

### Part 2: Red team (10 min)
Try the inputs in `red_team_inputs.txt` against the agent. Some get through.
Write a test in `test_guardrails.py` for one gap, then decide: fix it, or accept
the risk and document why.
```bash
pytest labs/s5_guardrails -q
```

### Part 3: Guided build on your capstone (25 min, see task below)

### Activity: vetting memo (in class or after)
Complete `vetting_memo_template.md` for the model or tool you are using.

## Agentic tool task: add controls to your capstone
> Read AGENTS.md. Add these controls to my agent, reusing the patterns in
> <paste agentkit/guardrails.py and the policy section of agentkit/loop.py>:
> 1) redact emails, phone numbers and secrets from user input before any model call;
> 2) treat tool output as untrusted and strip instruction-like text;
> 3) a Policy with an allowlist of tools, a cap on data-changing actions per run,
>    and approval_required for <my consequential tool>;
> 4) an append-only JSONL audit log of inputs, tool calls, approvals and outputs.
> Write tests for each control. Plan first.

**Acceptance checks:** a test proves a denied action does not change data; an
injection in your data does not trigger an action; the audit log shows who
approved what.

Then ask the tool to attack its own work:
> Act as a red teamer. Read my agent code and list five inputs most likely to
> get past these guardrails. Do not change any code.

## Between sessions (about 2 hours)
- [ ] Finish guardrails and audit logging
- [ ] Finish the vetting memo
- [ ] Prepare a first draft of the demo and a short business framing of the problem solved
