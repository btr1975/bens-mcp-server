"""
resources
"""

from bens_mcp_server.web_app import mcp


@mcp.resource("resource://greeting")
def get_greeting() -> str:
    """Provides a simple greeting message."""
    return "Hello from FastMCP Resources!"
