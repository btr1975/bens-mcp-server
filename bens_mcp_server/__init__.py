"""
init for bens_mcp_server
"""

from bens_mcp_server.web_app import mcp

import bens_mcp_server.routers.prompts.prompts
import bens_mcp_server.routers.resources.resources
import bens_mcp_server.routers.tools.tools
from bens_mcp_server.bens_mcp_server_cli import cli

web_app = mcp.http_app(path="/mcp")
