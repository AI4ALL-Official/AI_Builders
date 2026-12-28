# Instructor setup checklist

## Two weeks before session 1
- [ ] Send pre-work: setup steps from the top-level README, pandas primer, Kaggle walkthrough
- [ ] Confirm which AI coding tools learners' employers allow; collect blockers in a sheet
- [ ] Confirm the API key plan (see below) and tell learners in session 1
- [ ] Share the instructor GitHub usernames; learners add them as collaborators on private capstone repos
- [ ] Run `pytest -q` on a clean machine in mock mode and with a real key
- [ ] Send the decks with speaker notes to co-instructors and the TA privately. After editing a deck, replace the copy in `powerpoints/` with one that has no notes or comments
- [ ] Send the code review answer key to the TA privately. It is not in this repo, because the repo is public
- [ ] Count learners and book demo day facilitators (see below)
- [ ] Verify case study facts and links in `case_study_sources.md` are still current

## API key plan
**Default: mock mode for everyone.** All labs and the capstone run with no key and no cost.
The instructor demos on a real model with an instructor key. Real keys are optional:

| Option | When it fits | Rules |
|---|---|---|
| Mock mode (default) | Most learners have a chat subscription and no API key | None |
| Learner's own key | Learner wants real model results | Low spend limit, stored in `.env` as `AGENT_API_KEY` |
| Shared course key | AI4ALL funds access | A key made only for this course, a hard spend limit, sent privately, revoked after session 7 |

Never have learners set `ANTHROPIC_API_KEY`. Claude Code bills that key instead of
using their subscription.

## Demo day staffing (session 7)
The demo block is 60 minutes and each learner needs 7, so a room holds eight.

| Learners | Rooms and facilitators |
|---|---|
| Up to 8 | 1 |
| 9 to 16 | 2 (instructor and TA) |
| 17 to 24 | 3 (recruit 1 guest) |
| 25 to 32 | 4 (recruit 2 guests) |

- [ ] By session 4: recruit guest facilitators, such as AI4ALL staff or alumni
- [ ] In session 6: assign rooms and speaking order, and send guests the rubric
- [ ] No guest? A learner keeps time in that room, the room is recorded, and the instructor scores from the recording

## Before each session
- [ ] Run the session's labs once with the real model; outputs vary, so note anything surprising to use in class
- [ ] Reset demo data: labs call `init_db(reset=True)`; delete `logs/audit.jsonl` for a clean audit demo
- [ ] Update the case study slide if something more recent and relevant has happened

## Known learner blockers and fallbacks
| Blocker | Fallback |
|---|---|
| Employer blocks AI coding tools | Personal machine with fake data, or pair programming with a TA |
| Cannot install packages | Mock mode needs only the standard library plus pydantic and scikit-learn; a cloud notebook works too |
| No API access | Mock mode for all labs and the capstone; pair with someone with access for the real-model comparison |
| Cannot use workplace data | `capstone/public_scenarios.md` |
