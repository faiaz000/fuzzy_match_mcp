from mcp.server.fastmcp import FastMCP

from .tools import register_tools


mcp = FastMCP(
    name="Fuzzy Match MCP",
    instructions=(
        "Normalize, compare, explain, rank and group similar "
        "text values using deterministic fuzzy matching."
    ),
)

register_tools(mcp)


def main() -> None:
    """Start the MCP server using stdio."""
    mcp.run(transport="stdio")