"""Session 1 activity: score candidate problems against an agent-fit rubric.

Edit candidate_problems.json (add your own idea), then run:
    python labs/s1_agents/fit_rubric.py
    python labs/s1_agents/fit_rubric.py --interactive     # score a new idea by prompts

The weighted score is a conversation starter, not a verdict. The red flags
matter more than the total: one serious red flag can rule a problem out.
"""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).parent

CRITERIA = {
    # name: (weight, question to ask)
    "frequency": (1.0, "How often does this task happen? (1 rarely, 5 many times a day)"),
    "clear_success_criteria": (1.5, "Can you say clearly what a correct result looks like?"),
    "error_tolerance": (2.0, "How tolerable is a wrong result? (1 harmful, 5 easily caught and cheap)"),
    "reversibility": (2.0, "Can the agent's actions be undone? (1 never, 5 trivially)"),
    "data_access": (1.0, "Can the agent get the data it needs, within policy? (1 no, 5 yes)"),
    "verifiability": (1.5, "Can a person or a test check the output quickly?"),
    "low_judgment_needed": (1.0, "How little human judgment, empathy or negotiation is needed?"),
    "value_if_solved": (1.0, "How much time, money or frustration does solving it save?"),
}

RED_FLAGS = [
    (lambda s: s["error_tolerance"] <= 2 and s["reversibility"] <= 2,
     "Mistakes are costly AND hard to undo. Keep a human in the decision, or pick another problem."),
    (lambda s: s["data_access"] <= 2,
     "The agent may not be allowed to see the data it needs. Check governance before building."),
    (lambda s: s["clear_success_criteria"] <= 2,
     "No clear definition of correct. You will not be able to test it."),
    (lambda s: s["verifiability"] <= 2,
     "Hard to check outputs. Errors will be silent."),
    (lambda s: s["frequency"] <= 2 and s["value_if_solved"] <= 2,
     "Rare and low value. A checklist or script may be enough."),
]


def score(s: dict) -> float:
    total = sum(CRITERIA[k][0] * s[k] for k in CRITERIA)
    best = sum(w * 5 for w, _ in CRITERIA.values())
    return round(100 * total / best, 1)


def verdict(pct: float, flags: list[str]) -> str:
    if flags and pct < 70:
        return "Not a good fit as described"
    if flags:
        return "Possible fit, but redesign around the red flags"
    if pct >= 75:
        return "Strong candidate"
    if pct >= 55:
        return "Reasonable candidate; narrow the scope"
    return "Weak fit; consider a simpler tool"


def report(candidates: list[dict]) -> None:
    rows = []
    for c in candidates:
        s = c["scores"]
        missing = [k for k in CRITERIA if k not in s]
        if missing:
            print(f"! {c['name']} is missing scores for: {missing}")
            continue
        flags = [msg for test, msg in RED_FLAGS if test(s)]
        rows.append((score(s), c, flags))
    rows.sort(key=lambda r: r[0], reverse=True)
    for pct, c, flags in rows:
        print("-" * 72)
        print(f"{c['name']}  |  fit score {pct}/100  |  {verdict(pct, flags)}")
        print(f"  {c.get('description', '')}")
        weakest = sorted(CRITERIA, key=lambda k: c["scores"][k])[:2]
        print(f"  Weakest criteria: {', '.join(weakest)}")
        for f in flags:
            print(f"  RED FLAG: {f}")
    print("-" * 72)


def interactive() -> dict:
    name = input("Problem name: ").strip()
    desc = input("One-line description: ").strip()
    scores = {}
    for k, (_, q) in CRITERIA.items():
        while True:
            try:
                v = int(input(f"{q} [1-5]: "))
                if 1 <= v <= 5:
                    scores[k] = v
                    break
            except ValueError:
                pass
            print("  enter a number from 1 to 5")
    return {"name": name, "description": desc, "scores": scores}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=str(HERE / "candidate_problems.json"))
    ap.add_argument("--interactive", action="store_true")
    args = ap.parse_args()
    data = json.loads(Path(args.file).read_text())
    cands = data["candidates"]
    if args.interactive:
        cands.append(interactive())
    report(cands)
