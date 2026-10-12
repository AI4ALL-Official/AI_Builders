"""Tools your agent can call. Start with one read-only tool, then one action."""

CONSEQUENTIAL_TOOLS = set()  # names of tools that change data or the outside world


def example_lookup(query: str) -> str:
    """Read-only example tool. Replace with a real lookup against your system."""
    return f"No results for {query!r} yet."


TOOLS = [
    {
        "name": "example_lookup",
        "description": "Replace me. Say what the tool does, when to use it, and what it returns.",
        "input_schema": {"type": "object",
                         "properties": {"query": {"type": "string"}},
                         "required": ["query"]},
    },
]

FUNCTIONS = {"example_lookup": example_lookup}
