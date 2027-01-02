"""
FastMCP WebApp
"""

from fastmcp import FastMCP

from bens_mcp_server.routers.prompts.prompts import router as prompts_router
from bens_mcp_server.routers.resources.python_standards_resources import router as python_standards_resources_router
from bens_mcp_server.routers.tools.skills_tools import router as skills_tools_router
from bens_mcp_server.routers.tools.python_standards_tools import router as python_standards_tools_router
from bens_mcp_server.utils.constatnts import MCP_NAME, MCP_VERSION, MCP_INSTRUCTIONS

mcp = FastMCP(
    name=MCP_NAME,
    version=MCP_VERSION,
    instructions=MCP_INSTRUCTIONS,
)
mcp.mount(server=prompts_router, namespace=None)
mcp.mount(server=python_standards_resources_router, namespace=None)
mcp.mount(server=skills_tools_router, namespace=None)
mcp.mount(server=python_standards_tools_router, namespace=None)
web_app = mcp.http_app(path="/mcp")
