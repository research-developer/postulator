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
