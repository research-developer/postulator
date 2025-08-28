from __future__ import annotations
from .server import mcp
from .store import STORE


@mcp.resource("resource://postulations")
def all_postulations() -> list[dict]:
    """All postulations as JSON."""
    return STORE.list()


@mcp.resource("postulation://{id}")
def postulation_by_id(id: str) -> dict | None:
    """Single postulation by id as JSON."""
    return STORE.get(id)
