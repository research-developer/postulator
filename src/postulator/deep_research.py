from __future__ import annotations
import json
from typing import List, Dict, Any, Optional
from fastmcp import Context
from .server import mcp
from .store import STORE
from .prompts import rank_candidate_prompt, explore_frontier_prompt


@mcp.tool(name="search")
def dr_search(query: str) -> dict:
    """Return list of matching IDs for Deep Research."""
    return {"ids": STORE.search(query)}


@mcp.tool(name="fetch")
def dr_fetch(id: str) -> dict | None:
    """Return full record by ID for Deep Research."""
    return STORE.get(id)


@mcp.tool
def fetch_context_bundle(id: str, k: int = 10) -> dict:
    """Return a working set around a record: center, neighbors, backlinks, references, evidence."""
    rec = STORE.get(id)
    if not rec:
        return {}
    title = rec.get("title", "")
    # Basic nearest-neighbor via same STORE.search on title and aliases
    neighbors_ids: List[str] = STORE.search(title)[: k + 1]
    neighbors: List[dict] = []
    for nid in neighbors_ids:
        if nid == id:
            continue
        obj = STORE.get(nid)
        if obj:
            neighbors.append(obj)
        if len(neighbors) >= k:
            break
    return {
        "center": rec,
        "neighbors": neighbors,
        "backlinks": rec.get("backlinks", []),
        "references": rec.get("relatedPostulations", []),
        "evidence": rec.get("evidence", []),
    }


def _coerce_01(x: Any) -> Optional[float]:
    try:
        v = float(x)
    except Exception:
        return None
    if v != v:  # NaN
        return None
    if v < 0:
        return 0.0
    if v > 1:
        return 1.0
    return v


@mcp.tool
async def rank_candidates(
    ids: List[str] | None = None,
    snippets: List[str] | None = None,
    criteria: List[str] | None = None,
    ctx: Context | None = None,
) -> dict:
    """Score candidates by requested criteria (novelty/probability/recency).

    Returns: { "scores": [ { "key": str, "novelty": f|None, "probability": f|None, "recency": f|None, "rationale": str } ] }
    """
    ids = ids or []
    snippets = snippets or []
    criteria = criteria or ["novelty", "probability", "recency"]

    # Build a compact corpus context from existing titles/statements
    corpus_examples: List[str] = []
    for item in STORE.list()[:30]:  # cap to keep prompt small
        t = item.get("title", "")
        s = item.get("statement", "")
        if t or s:
            corpus_examples.append(f"- {t} :: {s}")
    context_text = "\n".join(corpus_examples)

    scores: List[Dict[str, Any]] = []

    # Rank ID-based candidates
    for cid in ids:
        obj = STORE.get(cid)
        if not obj:
            scores.append({"key": cid, "novelty": None, "probability": None, "recency": None, "rationale": "not found"})
            continue
        candidate_text = json.dumps({
            "@id": obj.get("@id"),
            "title": obj.get("title"),
            "statement": obj.get("statement"),
            "aliases": obj.get("aliases", []),
        }, ensure_ascii=False)
        prompt = rank_candidate_prompt(
            criteria_csv=",".join(criteria),
            candidate_text=candidate_text,
            context_text=context_text,
        )
        try:
            resp = await ctx.sample([{ "role": "user", "content": prompt }], temperature=0.2, max_tokens=220)
            data = json.loads(resp.text)
        except Exception:
            data = {}
        scores.append({
            "key": cid,
            "novelty": _coerce_01(data.get("novelty")),
            "probability": _coerce_01(data.get("probability")),
            "recency": _coerce_01(data.get("recency")),
            "rationale": data.get("rationale", ""),
        })

    # Rank free-text snippets
    for idx, snip in enumerate(snippets):
        prompt = rank_candidate_prompt(
            criteria_csv=",".join(criteria),
            candidate_text=snip,
            context_text=context_text,
        )
        try:
            resp = await ctx.sample([{ "role": "user", "content": prompt }], temperature=0.2, max_tokens=220)
            data = json.loads(resp.text)
        except Exception:
            data = {}
        scores.append({
            "key": f"snippet:{idx}",
            "novelty": _coerce_01(data.get("novelty")),
            "probability": _coerce_01(data.get("probability")),
            "recency": _coerce_01(data.get("recency")),
            "rationale": data.get("rationale", ""),
        })

    return {"scores": scores}


def _slugify(s: str) -> str:
    return "frontier:" + "".join(ch.lower() if ch.isalnum() else "-" for ch in s).strip("-")


@mcp.tool
async def explore_frontier(
    query: str,
    depth: int = 2,
    fanout: int = 5,
    sort_by: str = "novelty",  # "novelty" | "probability" | "recency"
    ctx: Context | None = None,
) -> dict:
    """Expand a topic into adjacent subjects up to depth, ranking per node by a criterion.

    Returns: { "nodes": [{id,title,statement,scores}], "edges": [{sourceId,targetId,relationship,strength}], "trace": [...] }
    """
    sort_by = sort_by if sort_by in {"novelty", "probability", "recency"} else "novelty"
    nodes: Dict[str, Dict[str, Any]] = {}
    edges: List[Dict[str, Any]] = []
    trace: List[Dict[str, Any]] = []

    root_id = _slugify(query)
    nodes[root_id] = {"id": root_id, "title": query, "statement": query, "scores": {}}

    frontier = [(root_id, query)]
    for d in range(1, max(1, depth) + 1):
        next_frontier: List[tuple[str, str]] = []
        level_gen: List[Dict[str, Any]] = []
        guidance = f"depth={d}, prefer items that optimize {sort_by}"
        # Generate candidates for each item currently in frontier
        for parent_id, parent_text in frontier:
            prompt = explore_frontier_prompt(parent_text, guidance)
            try:
                resp = await ctx.sample([{ "role": "user", "content": prompt }], temperature=0.4, max_tokens=600)
                items = json.loads(resp.text)
                if not isinstance(items, list):
                    items = []
            except Exception:
                items = []

            # Rank each generated item
            snippets = [json.dumps({"title": it.get("title"), "statement": it.get("statement"), "hint": it.get("hint")}, ensure_ascii=False) for it in items]
            ranked = await rank_candidates(ids=None, snippets=snippets, criteria=[sort_by], ctx=ctx)
            scored = []
            for it, sc in zip(items, ranked.get("scores", [])):
                score_val = sc.get(sort_by)
                scored.append((it, score_val if isinstance(score_val, (int, float)) else 0.0))
            # Keep top-k per parent
            scored.sort(key=lambda x: x[1], reverse=True)
            topk = scored[: max(1, fanout)]

            for it, s in topk:
                title = it.get("title") or it.get("statement") or "untitled"
                nid = _slugify(f"{query}-{d}-{title}")
                if nid not in nodes:
                    nodes[nid] = {
                        "id": nid,
                        "title": title,
                        "statement": it.get("statement", ""),
                        "hint": it.get("hint", ""),
                        "scores": {sort_by: s},
                    }
                edges.append({
                    "sourceId": parent_id,
                    "targetId": nid,
                    "relationship": "similar",
                    "strength": float(s) if isinstance(s, (int, float)) else 0.0,
                })
                next_frontier.append((nid, title))
                level_gen.append({"parent": parent_id, "child": nid, "title": title, "score": s})

        trace.append({"depth": d, "generated": level_gen})
        frontier = next_frontier

    # Convert nodes dict to list
    return {"nodes": list(nodes.values()), "edges": edges, "trace": trace}
