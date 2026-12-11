"""
tools
"""

from bens_mcp_server.web_app import mcp


@mcp.tool
def add(a: int, b: int) -> int:
    """Adds two integer numbers together."""
    return a + b
