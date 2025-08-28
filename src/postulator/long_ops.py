from __future__ import annotations
import asyncio
from fastmcp import Context
from .server import mcp


@mcp.tool
async def rebuild_indexes(ctx: Context) -> str:
    await ctx.info("Rebuilding indexes…")
    total = 5
    for i in range(total):
        await asyncio.sleep(0.2)
        await ctx.report_progress(progress=i + 1, total=total, message=f"Phase {i + 1}/{total}")
    await ctx.info("Index rebuild completed.")
    return "ok"
