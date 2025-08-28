from __future__ import annotations
from .server import mcp
from .store import STORE


@mcp.tool(name="search")
def dr_search(query: str) -> dict:
    """Return list of matching IDs for Deep Research."""
    return {"ids": STORE.search(query)}


@mcp.tool(name="fetch")
def dr_fetch(id: str) -> dict | None:
    """Return full record by ID for Deep Research."""
    return STORE.get(id)
