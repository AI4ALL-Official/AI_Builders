# Lightweight deployment options

| Option | Good for | Effort | Watch out for |
|---|---|---|---|
| Streamlit Community Cloud | Quick demos from a GitHub repo | Low | Public by default unless you restrict viewers; use its secrets settings |
| Hugging Face Spaces (Streamlit or Gradio) | Shareable demos, simple access control | Low | Check visibility settings; storage resets on restart, so send logs somewhere durable |
| Internal VM or container behind company SSO | Real internal use | Medium | Needs IT help; usually the right answer for workplace data |
| Slack or Teams bot | Meeting users where they already work | Medium | Permission scopes, who can trigger actions, message retention |
| Scheduled script (cron, GitHub Actions) | Agents that run on a timer, such as nightly triage | Low to medium | No human in the loop by default; route actions to a review queue |

## What changes once other people use it
- **Identity:** know who made each request. No anonymous write access.
- **Secrets:** use the platform secret store. Rotate keys if one ever lands in a repo.
- **Limits:** rate limits per user, a cap on actions per run, and a monthly spend alert.
- **Monitoring:** review the usage report weekly. Track blocked actions, early stops, and approval rates.
- **Failure handling:** what users see when the model API is down or slow. Show a clear error message instead of an endless spinner.
- **Ownership:** a named owner, a way to report problems, and a way to turn it off quickly.

## If your employer blocks deployment
Deploy with fake data on a personal account, record the demo, and describe in
your write-up what an internal deployment would need. This counts as a complete capstone.
