# Postulator MCP Server

An MCP server for theoretical postulation development – create, read, update, list, search, annotate, and cross‑reference Postulations/Conjectures/Theorems using a JSON‑LD friendly schema. Built with FastMCP.

## Features (MVP)
- CRUD for Postulations
- Annotations, Evidence, Backlinks, Cross‑references
- Search (title/statement/aliases)
- Resources: list all, get by id
- Prompt‑assisted drafting of new entries (LLM sampling)
- Interactive curation (user elicitation) to fill missing fields

## Repo layout
```
postulator/
  ├─ src/postulator/
  │   ├─ server.py           # FastMCP server bootstrap
  │   ├─ models.py           # Types generated from JSON Schema
  │   ├─ store.py            # File‑backed persistence + search
  │   ├─ api_tools.py        # CRUD + annotate + cross‑ref tools
  │   ├─ resources.py        # Read‑only resources/templates
  │   ├─ prompts.py          # Prompt templates
  │   ├─ assistive_tools.py  # LLM drafting tool
  │   ├─ curator_tools.py    # User elicitation for required fields
  │   ├─ deep_research.py    # Optional search/fetch pair
  │   └─ long_ops.py         # Progress/logging demo tool
  ├─ data/postulations.json  # Storage (JSON on disk)
  ├─ tests/test_server.py    # Deterministic unit test with Client
  ├─ postulate_schema.json   # Attached schema (JSON‑LD aligned)
  ├─ fastmcp.json            # Project configuration
  ├─ pyproject.toml          # Dependencies / build config
  └─ scripts/                # Run helpers
```

## Quickstart
1) Install Python 3.10+
2) Create a virtualenv and install deps
```
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e .
```
3) Run the server (HTTP)
```
python -m postulator.server
```
Or via stdio (for desktop MCP clients):
```
python -m postulator.server --stdio
```

## Using with FastMCP Clients
- Discover and call tools: CRUD, search, annotate, link
- Use resources:
  - resource://postulations
  - postulation://{id}
- LLM sampling and elicitation are used by `draft_postulation` and `curate_postulation` respectively.

## Notes
- IDs: use stable URI‑like values for `@id` (e.g., https://example.org/p/<slug>)
- All writes validate against the generated types from `postulate_schema.json`.
- Upgrade path: swap the file store for SQLite or a graph DB; keep tool signatures the same.

## Next steps
- Advanced search filters and scoring
- Auto backlink propagation on link operations
- Export/import (JSON‑LD, NDJSON)
- Auth (Bearer in dev, OAuth in prod)
