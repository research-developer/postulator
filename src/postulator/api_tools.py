from __future__ import annotations
from fastmcp import Context
from .store import STORE
from .server import mcp


@mcp.tool
def create_postulation(p: dict) -> dict:
    """Create a postulation (id, type, title, statement required)."""
    _ = STORE.upsert_raw(p)
    return p


@mcp.tool
def get_postulation(id: str) -> dict | None:
    """Fetch a postulation by @id."""
    return STORE.get(id)


@mcp.tool
def update_postulation(id: str, patch: dict) -> dict | None:
    """Partial update (merge/patch) for a postulation."""
    return STORE.update(id, patch)


@mcp.tool
def list_postulations() -> list[dict]:
    """List all postulations."""
    return STORE.list()


@mcp.tool
def search_postulations(query: str) -> dict:
    """Basic full-text search over title/statement/aliases."""
    hits = STORE.search(query)
    return {"ids": hits}


@mcp.tool
def add_annotation(id: str, annotation: dict) -> dict | None:
    """Append an annotation entry."""
    p = STORE.get(id)
    if not p:
        return None
    anns = p.get("annotations", []) or []
    anns.append(annotation)
    p["annotations"] = anns
    STORE.upsert_raw(p)
    return p


@mcp.tool
def add_evidence(id: str, evidence: dict) -> dict | None:
    """Append evidence entry."""
    p = STORE.get(id)
    if not p:
        return None
    evs = p.get("evidence", []) or []
    evs.append(evidence)
    p["evidence"] = evs
    STORE.upsert_raw(p)
    return p


@mcp.tool
def link_related(id: str, ref: dict) -> dict | None:
    """Add a cross-reference to related postulations/theorems."""
    p = STORE.get(id)
    if not p:
        return None
    rels = p.get("relatedPostulations", []) or []
    rels.append(ref)
    p["relatedPostulations"] = rels
    STORE.upsert_raw(p)
    return p


@mcp.tool
def add_backlink(id: str, backlink: dict) -> dict | None:
    """Record a backlink (incoming citation)."""
    p = STORE.get(id)
    if not p:
        return None
    bls = p.get("backlinks", []) or []
    bls.append(backlink)
    p["backlinks"] = bls
    STORE.upsert_raw(p)
    return p
