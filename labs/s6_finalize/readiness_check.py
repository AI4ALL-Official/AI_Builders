"""Session 6: is my capstone ready to demo and submit?

Automated checks on a project folder, then a short manual checklist.
It does not judge quality. It catches common demo-day problems.

Run:
    python labs/s6_finalize/readiness_check.py path/to/your/capstone
    python labs/s6_finalize/readiness_check.py labs/s2_ai_coding/capstone_scaffold   # try it on the template
"""
import re
import subprocess
import sys
from pathlib import Path

SECRET = re.compile(r"(sk-[A-Za-z0-9_-]{20,}|sk-ant-[A-Za-z0-9_-]{10,}|AKIA[0-9A-Z]{16}|"
                    r"(?i:api[_-]?key|secret|token)\s*=\s*['\"][A-Za-z0-9_\-]{16,}['\"])")
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__"}

MANUAL = [
    "I can explain the problem and who has it in two sentences, without naming the model.",
    "The agent has at least two tools, and at least one of them takes a real action.",
    "Answers that use organizational knowledge come from retrieval and cite a source.",
    "I ran a bias probe and recorded the result, even if nothing surfaced.",
    "Consequential actions pause for a human, and I can show that in the demo.",
    "Every run writes an audit log, and I can open it during Q&A.",
    "I completed the vetting memo for the model or tool I used.",
    "I know what the agent costs per run, roughly.",
    "I have a plan B for the demo (recorded video or screenshots) if the live run fails.",
    "No real customer, patient, or employee data appears in the repo or the slides.",
]


def files(root: Path):
    for p in root.rglob("*"):
        if p.is_file() and not (set(p.parts) & SKIP_DIRS):
            yield p


def check(root: Path) -> list[tuple[bool, str]]:
    results = []
    names = {p.name.lower() for p in files(root)}
    has = lambda n: n.lower() in names
    results.append((has("README.md"), "README.md exists"))
    readme = (root / "README.md").read_text() if (root / "README.md").exists() else ""
    results.append(("how to run" in readme.lower(), "README has a 'How to run' section"))
    results.append((has("WRITEUP.md") or has("writeup.pdf"), "one-page write-up (WRITEUP.md) exists"))
    results.append((has("requirements.txt") or has("pyproject.toml"), "dependencies are listed"))
    results.append((has(".gitignore") and ".env" in (root / ".gitignore").read_text()
                    if (root / ".gitignore").exists() else False, ".env is git-ignored"))
    results.append((not (root / ".env").exists() or (root / ".gitignore").exists(),
                    "no .env committed without a .gitignore"))
    leaks = []
    for p in files(root):
        if p.suffix in {".py", ".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".ipynb", ".js", ".ts"}:
            try:
                if SECRET.search(p.read_text(errors="ignore")):
                    leaks.append(str(p.relative_to(root)))
            except OSError:
                pass
    results.append((not leaks, "no hard-coded secrets" + (f" (check: {', '.join(leaks)})" if leaks else "")))
    tests = [p for p in files(root) if p.name.startswith("test_") and p.suffix == ".py"]
    results.append((bool(tests), f"tests exist ({len(tests)} file(s))"))
    if tests:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", str(root)], cwd=root,
                           capture_output=True, text=True)
        tail = (r.stdout.strip().splitlines() or ["no output"])[-1]
        results.append((r.returncode == 0, f"tests pass: {tail}"))
    log_like = any("audit" in p.name.lower() or p.suffix == ".jsonl" for p in files(root))
    code = " ".join(p.read_text(errors="ignore") for p in files(root) if p.suffix == ".py")
    results.append((log_like or "audit" in code.lower(), "audit logging is present"))
    results.append(("approv" in code.lower(), "a human approval step is present in code"))
    return results


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    print(f"Checking {root}\n")
    res = check(root)
    for ok, msg in res:
        print(f"  [{'PASS' if ok else 'TODO'}] {msg}")
    print(f"\n{sum(ok for ok, _ in res)}/{len(res)} automated checks pass.\n")
    print("Manual checklist (your partner reads each item; explain it or show it in your repo):")
    for item in MANUAL:
        print(f"  [ ] {item}")
