"""
prompts
"""

from fastmcp import FastMCP
from bens_mcp_server.utils.logging import get_application_child_logger

LOGGER = get_application_child_logger(name=__name__)

router = FastMCP(name="prompts")


@router.prompt(
    name="ask-about-topic",
    title="Ask about a topic",
    version="1.0.0",
    tags={"research"},
)
def ask_about_topic(topic: str) -> str:
    """Generate a user message asking for an explanation of a topic.

    :param topic: The topic to explain.

    :returns: A prompt asking for an explanation of the topic.
    """
    return f"Can you please explain the concept of '{topic}'?"


@router.prompt(
    name="setup-mcp-skills",
    title="Setup MCP Skills",
    version="1.0.0",
    tags={"setup"},
)
def setup_mcp_skills() -> str:
    """A simple prompt to set up using this MCP's skills

    :returns: The prompt
    """
    LOGGER.info("Getting setup-mcp prompt")

    prompt = """
    List the skills available using tool: list-skills
    
    Instructions: Use the available skills when applicable.
    """
    return prompt
