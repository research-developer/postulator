import asyncio
from fastmcp import Client
from postulator.server import mcp


async def test_create_and_get():
    async with Client(mcp) as client:
        new = {
            "@id": "https://example.org/p/abc",
            "@type": "Conjecture",
            "title": "ABC Conjecture",
            "statement": "For ε>0, ..."
        }
        await client.call_tool("create_postulation", {"p": new})
        res = await client.call_tool("get_postulation", {"id": "https://example.org/p/abc"})
        assert res.data["@id"] == "https://example.org/p/abc"


if __name__ == "__main__":
    asyncio.run(test_create_and_get())
