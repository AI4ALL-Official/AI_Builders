# Session 7: Shipping and Showcase

## Guided build: deploy and share access (25 min)

### Run the reference app locally
```bash
pip install streamlit
streamlit run labs/s7_shipping/app.py
```
Open it in two browser windows. In one, act as a user: "Close ticket T-1016,
the monitor was delivered." In the other, tick "I am a reviewer" and approve
the queued action. The person chatting and the person approving are
different people, which is the main change once others depend on the agent.

### Look at it like an operator
```bash
python labs/s7_shipping/usage_report.py
```
Runs, users, tool calls, blocked actions, approvals, tokens, and estimated
cost, all from the audit log. Decide which number would make you pause the agent.

### Deploy your capstone
Pick a path from `deployment_options.md`. Minimum bar for today: one colleague
(or classmate) can use it without your laptop being involved, and you can see
their usage in your log.

## Agentic tool task: ship it
> Read AGENTS.md. Help me deploy this agent to <platform>. Wrap it in a minimal
> Streamlit app modeled on <paste labs/s7_shipping/app.py>. Read secrets from
> the platform's secret store, not files. Add a usage report from the audit log.
> List every manual step I must do in the platform's web console, in order.

No API key? Deploy in mock mode: leave `AGENT_API_KEY` unset and the app runs on the
mock model. With a key, store it as `AGENT_API_KEY` in the platform's secret store.

**Acceptance checks:** a classmate can open the link and complete one request;
no secret is in the repo; approvals and usage appear in the log.

## Capstone demos (60 min)
Parallel rooms of up to eight people, 7 minutes each: 5 to present, 2 for questions,
written peer feedback, and changeover (see `capstone/README.md`). One person per room
keeps time and calls the next presenter.

## Between sessions (after the course)
- [ ] Submit the capstone repository, demo, and one-page write-up
- [ ] Complete the post-program survey
