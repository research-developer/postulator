from __future__ import annotations
from fastmcp import Context
from .models import Postulation, Person
from .store import STORE
from .server import mcp


@mcp.tool
async def curate_postulation(p: Postulation, ctx: Context) -> Postulation:
    """If required fields are missing, elicit them from the user interactively."""
    missing = [f for f in ["@id", "@type", "title", "statement"] if not getattr(p, f, None)]

    for f in missing:
        res = await ctx.elicit(f"Provide a value for '{f}'", response_schema={"type": "string"})
        if res.action == "accept":
            setattr(p, f, res.data)
        else:
            raise ValueError(f"Missing required field: {f}")

    if not getattr(p, "authors", None):
        res = await ctx.elicit("Author name?", response_schema={"type": "string"})
        if res.action == "accept" and res.data:
            author = Person(name=res.data)
            setattr(p, "authors", [author])
        else:
            setattr(p, "authors", [])

    return STORE.upsert(p)
