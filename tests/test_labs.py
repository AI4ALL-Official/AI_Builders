"""Instructor smoke test: every lab runs end to end in mock mode.

Run before each cohort (and after any edit):  pytest tests -q
"""
import os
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
