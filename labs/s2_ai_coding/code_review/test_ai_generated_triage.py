"""Tests for the AI-generated helpers. Several of these FAIL on purpose.

Run: pytest labs/s2_ai_coding/code_review -q
Passing tests do not mean the code is correct. Compare the failures with your
review notes: what did the tests catch that you missed, and what did you catch
that no test checks?
"""
import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
pytest.importorskip("requests")
from ai_generated_triage import (extract_asset_tag, first_response_deadline,  # noqa: E402
                                 guess_priority, is_duplicate, sort_queue)


def test_sort_queue_most_urgent_first():
    q = [{"id": 1, "priority": "P3"}, {"id": 2, "priority": "P1"}, {"id": 3, "priority": "P4"}]
    assert [t["priority"] for t in sort_queue(q)] == ["P1", "P3", "P4"]


def test_first_response_p2_is_one_hour():
    t0 = datetime(2026, 10, 1, 9, 0)
    assert first_response_deadline(t0, "P2") == datetime(2026, 10, 1, 10, 0)


def test_duplicate_ignores_case():
    assert is_duplicate("vpn authentication failed", ["Cannot connect to VPN", "VPN Authentication Failed"])


def test_asset_tag_full_number():
    assert extract_asset_tag("Screen flickers. Asset tag BL-44821.") == "BL-44821"


def test_download_is_not_an_outage():
    assert guess_priority("Download of the new Slack version is slow") != "P1"
