from __future__ import annotations
import json
from fastmcp import Context
from .server import mcp
from .models import Postulation
from .prompts import draft_postulation_prompt


@mcp.tool
async def draft_postulation(title: str, context: str, ctx: Context) -> Postulation:
    """Use client's LLM to draft a candidate postulation JSON, then validate to typed Postulation."""
    prompt_text = draft_postulation_prompt(title, context)
    response = await ctx.sample([
        {"role": "user", "content": prompt_text}
    ], temperature=0.3, max_tokens=800)
    data = json.loads(response.text)
    return Postulation(**data)
