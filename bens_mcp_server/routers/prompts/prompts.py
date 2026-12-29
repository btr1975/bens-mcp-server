"""
prompts
"""

from bens_mcp_server.web_app import mcp
from bens_mcp_server.utils.logging import get_application_child_logger

LOGGER = get_application_child_logger(name=__name__)


@mcp.prompt(
    name="ask-about-topic",
    title="Ask about a topic",
    version="1.0.0",
    tags={"prompts"},
)
def ask_about_topic(topic: str) -> str:
    """Generate a user message asking for an explanation of a topic.

    :param topic: The topic to explain.

    :returns: A prompt asking for an explanation of the topic.
    """
    return f"Can you please explain the concept of '{topic}'?"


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
