from __future__ import annotations
from .server import mcp


@mcp.prompt
def draft_postulation_prompt(title: str, context: str) -> str:
    return f"""
You are a mathematical research assistant. Create a JSON object that conforms to this shape:

- @id: a proposed persistent URI (e.g., https://example.org/postulations/<slug>)
- @type: one of ["Postulation", "Conjecture", "Theorem", "Hypothesis", "Lemma"]
- title: {title}
- statement: A concise, formal statement.
- authors: array of {{ name: string }}
- dateProposed: ISO date (YYYY-MM-DD)
- aliases: array of strings (if any)
- proofStatus: {{ status: "open"|"proven"|"disproven"|"partial", confidence: 0..1 }}
- relatedPostulations: array of {{ "@id": uri, relationship: string }}
- evidence: array of {{ type: "analytical"|"computational"|"experimental"|"counterexample"|"proof-sketch", description: string, confidence: 0..1 }}

Constraints:
- Produce compact, valid JSON only. No comments or explanations.
- Avoid hallucinating unrelated theorems; include placeholders only if uncertain.

Context:
{context}
"""


@mcp.prompt
def rank_candidate_prompt(criteria_csv: str, candidate_text: str, context_text: str) -> str:
    return f"""
You are evaluating a research candidate relative to an existing corpus.
Return a compact JSON object with scores in [0,1] for each requested criterion.

RequestedCriteria: [{criteria_csv}]

Candidate:
{candidate_text}

CorpusContext:
{context_text}

Output JSON shape strictly:
{{
  "novelty": number | null,
  "probability": number | null,
  "recency": number | null,
  "rationale": string
}}

Notes:
- "novelty": higher means more novel relative to corpus.
- "probability": plausibility that the candidate is true/useful.
- "recency": how recent the idea/evidence appears (use provided context only).
- If a criterion is not requested, set it to null.
"""


@mcp.prompt
def explore_frontier_prompt(query: str, guidance: str) -> str:
    return f"""
You help expand a research frontier starting from a seed query.
Generate a small set of adjacent subjects and brief labels that could be explored next.
Return compact JSON array with objects having fields: title, statement, hint.

SeedQuery: {query}
Guidance: {guidance}

Output JSON array only, no prose. Example:
[
  {{"title": "<short title>", "statement": "<one-sentence description>", "hint": "<why it's adjacent>"}}
]
"""
