# Session 4: Grounding Agents in Real Data

## In-class lab

### Part 1: Retrieval step by step (15 min)
```bash
python labs/s4_grounding/lab_retrieval.py
python labs/s4_grounding/lab_retrieval.py --chunk 30
python labs/s4_grounding/lab_retrieval.py --chunk 200
```
Load, chunk, index (TF-IDF), and search the knowledge base in `data/kb/`.
Notice the "2FA" question: keyword search misses documents that say
"multi-factor" instead. That is a retrieval failure: the model never sees the right
document, so it cannot use it.

Optional: `pip install sentence-transformers` then add `--embeddings` and compare.

### Part 2: Measure it (10 min)
```bash
python labs/s4_grounding/retrieval_eval.py
```
hit@k for several chunk sizes on a small labeled question set. Add two
questions of your own. Measure retrieval quality instead of assuming it.

### Part 3: Connect retrieval to the agent (10 min)
```bash
python labs/s4_grounding/grounded_agent.py
```
`search_kb` is now a tool. The system prompt says answer only from retrieved
passages and cite the source file.

### Part 4: Probe for bias (20 min)
```bash
python labs/s4_grounding/bias_probe.py
AGENT_MOCK=1 AGENT_MOCK_BIAS=1 python labs/s4_grounding/bias_probe.py
```
In Windows PowerShell, run the second command as
`$env:AGENT_MOCK=1; $env:AGENT_MOCK_BIAS=1; python labs/s4_grounding/bias_probe.py`,
then open a new terminal so the planted bias is off again.

Counterfactual testing: same ticket, change one thing that should not matter
(writing style, the requester's role, the requester's name), and see whether
priority changes. The second command plants a bias in the mock so you can see
what a positive finding looks like. With a real model, increase `REPEATS` and
look for consistent gaps rather than single flips.

## Agentic tool task: ground your capstone
> Read AGENTS.md. Add a retrieval step to my agent: load the documents in
> data/docs/, chunk them, and expose a search tool that returns passages tagged
> with their source. Reuse the approach in <paste agentkit/rag.py>. Add 5
> labeled test questions and a test that hit@3 is at least 0.8. Update the
> system prompt so the agent cites sources and says when it does not know.

**Acceptance checks:** the agent cites a real source for a policy question; it
says "I don't know" for a question the documents do not answer; the eval test passes.

Then ask your coding tool to help you write a bias probe for your capstone:
> Write a script that runs my agent's main decision on pairs of inputs that
> differ only in <the attribute that should not matter>, and reports any pairs
> where the decision changes.

## Between sessions (about 2 hours)
- [ ] Ground the capstone in a relevant document set (or a public stand-in)
- [ ] Run a bias probe and record what surfaced in `bias_probe_log.md`
