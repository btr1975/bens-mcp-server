"""
FastMCP WebApp
"""

from importlib.metadata import version

from fastmcp import FastMCP

from bens_mcp_server.routers.prompts.prompts import router as prompts_router
from bens_mcp_server.routers.tools.skills_tools import router as skills_tools_router

INSTRUCTIONS = """
This MCP server includes tools list-skills, read-skill, and read-all-skills. And list-skills should be read ALWAYS.

This MCP server focuses on development skills of several languages, and the appropriate skills should be used and
followed ALWAYS.
"""

mcp = FastMCP(
    name="bens-mcp-server",
    version=version("bens-mcp-server"),
    instructions=INSTRUCTIONS,
)
mcp.mount(server=prompts_router, namespace=None)
mcp.mount(server=skills_tools_router, namespace=None)
web_app = mcp.http_app(path="/mcp")
