"""Instructor smoke test: every lab runs end to end in mock mode.

Run before each cohort (and after any edit):  pytest tests -q
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LABS = [
    "labs/s1_agents/text_vs_action.py",
    "labs/s1_agents/fit_rubric.py",
    "labs/s2_ai_coding/structured_output.py",
    "labs/s3_tool_calling/lab_tool_agent.py",
    "labs/s3_tool_calling/debug_tool_choice.py",
    "labs/s4_grounding/lab_retrieval.py",
    "labs/s4_grounding/retrieval_eval.py",
    "labs/s4_grounding/grounded_agent.py",
    "labs/s4_grounding/bias_probe.py",
    "labs/s5_guardrails/safe_agent.py",
    "labs/s7_shipping/usage_report.py",
]


@pytest.mark.parametrize("script", LABS)
def test_lab_runs(script):
    env = {**os.environ, "AGENT_MOCK": "1"}
    r = subprocess.run([sys.executable, script], cwd=ROOT, env=env, capture_output=True,
                       text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-2000:]


def test_planted_bias_is_detected():
    env = {**os.environ, "AGENT_MOCK": "1", "AGENT_MOCK_BIAS": "1"}
    r = subprocess.run([sys.executable, "labs/s4_grounding/bias_probe.py"], cwd=ROOT, env=env,
                       capture_output=True, text=True, timeout=120)
    assert "DIFFERS" in r.stdout


def test_text_only_model_does_not_create_ticket():
    env = {**os.environ, "AGENT_MOCK": "1"}
    r = subprocess.run([sys.executable, "labs/s1_agents/text_vs_action.py"], cwd=ROOT, env=env,
                       capture_output=True, text=True, timeout=120)
    assert "before: 20, after: 20" in r.stdout and "before: 20, after: 21" in r.stdout


def test_guardrail_suite():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "labs/s5_guardrails"], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout[-2000:]


def _scaffold_env(**extra):
    drop = {"AGENT_API_KEY", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "AGENT_MOCK"}
    return {**{k: v for k, v in os.environ.items() if k not in drop}, **extra}


@pytest.fixture
def scaffold(tmp_path):
    """A learner's copy of the capstone scaffold, outside this repo."""
    return Path(shutil.copytree(ROOT / "labs/s2_ai_coding/capstone_scaffold", tmp_path / "capstone",
                                ignore=shutil.ignore_patterns(".env", "__pycache__", ".pytest_cache")))


def test_scaffold_runs_and_passes_its_tests_without_a_key(scaffold):
    shutil.copy(scaffold / ".env.example", scaffold / ".env")
    for args in (["-m", "src.agent", "hello"], ["-c", "import pytest; raise SystemExit(pytest.main(['-q']))"]):
        r = subprocess.run([sys.executable, *args], cwd=scaffold, env=_scaffold_env(),
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]


def test_scaffold_reads_the_key_from_dotenv(scaffold):
    (scaffold / ".env").write_text("AGENT_API_KEY=placeholder\n")
    code = "from src.llm import get_client; print(get_client().api_key)"
    r = subprocess.run([sys.executable, "-c", code], cwd=scaffold, env=_scaffold_env(),
                       capture_output=True, text=True, timeout=120)
    assert r.stdout.strip() == "placeholder", r.stderr[-2000:]
