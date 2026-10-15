# Instructor setup checklist

## Two weeks before session 1
- [ ] Send pre-work: setup steps from the top-level README, pandas primer, Kaggle walkthrough
- [ ] Confirm which AI coding tools learners' employers allow; collect blockers in a sheet
- [ ] Decide the API key plan: learner keys, a shared course key with spend limits, or mock mode
- [ ] Share the instructor GitHub usernames; learners add them as collaborators on private capstone repos
- [ ] Run `pytest -q` on a clean machine in mock mode and with a real key
- [ ] Verify case study facts and links in `case_study_sources.md` are still current

## Before each session
- [ ] Run the session's labs once with the real model; outputs vary, so note anything surprising to use in class
- [ ] Reset demo data: labs call `init_db(reset=True)`; delete `logs/audit.jsonl` for a clean audit demo
- [ ] Update the case study slide if something more recent and relevant has happened

## Known learner blockers and fallbacks
| Blocker | Fallback |
|---|---|
| Employer blocks AI coding tools | Personal machine with fake data, or pair programming with a TA |
| Cannot install packages | Mock mode needs only the standard library plus pydantic and scikit-learn; a cloud notebook works too |
| No API access | Mock mode for all labs; pair with someone with access for the real-model comparison |
| Cannot use workplace data | `capstone/public_scenarios.md` |
