"""
prompts
"""

from bens_mcp_server.web_app import mcp
from bens_mcp_server.utils.logging import get_application_child_logger

LOGGER = get_application_child_logger(name=__name__)


@mcp.prompt(
    name="setup-mcp",
    title="Setup MCP",
    version="1.0.0",
    tags={"prompts"},
)
def setup_mcp() -> str:
    """A simple prompt to set up using this MCP

    :returns: The prompt
    """
    LOGGER.info("Getting setup-mcp prompt")

    prompt = f"""
    MCP Name: {mcp.name}
    MCP Version: {mcp.version}
    Instructions: {mcp.instructions}
    """
    return prompt
