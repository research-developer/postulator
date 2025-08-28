from fastmcp import FastMCP

mcp = FastMCP(
    name="Postulation Server",
    instructions="Create, annotate, and cross-reference theoretical postulations.",
)

# Ensure tools/resources/prompts are registered on import
from . import api_tools  # noqa: F401
from . import resources as _resources  # noqa: F401
from . import prompts as _prompts  # noqa: F401
from . import assistive_tools as _assist  # noqa: F401
from . import curator_tools as _curator  # noqa: F401
from . import deep_research as _dr  # noqa: F401
from . import long_ops as _ops  # noqa: F401


def main():
    import sys
    if "--stdio" in sys.argv:
        mcp.run()  # stdio
    else:
        mcp.run(transport="http", host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
