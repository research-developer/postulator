import asyncio
from fastmcp import Client
from postulator.server import mcp

async def main():
    async with Client(mcp) as client:
        new = {
            "@id": "https://example.org/p/abc",
            "@type": "Conjecture",
            "title": "ABC Conjecture",
            "statement": "For ε>0, ..."
        }
        print("create:")
        res = await client.call_tool("create_postulation", {"p": new})
        print(res.data)

        print("get:")
        res = await client.call_tool("get_postulation", {"id": new["@id"]})
        print(res.data)

        print("search:")
        res = await client.call_tool("search_postulations", {"query": "ABC"})
        print(res.data)

        print("annotate:")
        ann = {
            "annotator": {"name": "Preston"},
            "content": "Quick note",
            "dateCreated": "2025-08-27T05:00:00Z",
            "type": "comment",
            "targets": [new["@id"] + "#statement"]
        }
        res = await client.call_tool("add_annotation", {"id": new["@id"], "annotation": ann})
        print("annotations count:", len(res.data.get("annotations", [])))

        print("resources list:")
        res2 = await client.read_resource("resource://postulations")
        print("count:", len(res2))

        # Encode @id for URI safety in resource template
        import urllib.parse
        rid = urllib.parse.quote(new['@id'], safe='')
        res3 = await client.read_resource(f"postulation://{rid}")
        print("resource by id title:", res3.get("title"))

if __name__ == "__main__":
    asyncio.run(main())
