from src.tools import FUNCTIONS, TOOLS


def test_every_tool_has_a_function():
    assert {t["name"] for t in TOOLS} == set(FUNCTIONS)


def test_every_tool_description_is_specific():
    for t in TOOLS:
        assert len(t["description"]) > 40, f"{t['name']} needs a clearer description"
