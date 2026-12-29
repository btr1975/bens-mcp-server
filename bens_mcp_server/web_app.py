"""
FastMCP WebApp
"""

from pathlib import Path
from importlib.metadata import version

from fastmcp import FastMCP
from fastmcp.skills.provider import SkillsDirectoryProvider

INSTRUCTIONS = """
This MCP server includes tools list-skills, read-skill, and read-all-skills. And list-skills should be read ALWAYS.

This MCP server focuses on development skills of several languages, and the appropriate skills should be used and
followed ALWAYS.
"""

skills_directory = Path(__file__).parent.joinpath("skills").resolve()

skills_directory_provider = SkillsDirectoryProvider(roots=skills_directory)


mcp = FastMCP(
    name="bens-mcp-server",
    version=version("bens-mcp-server"),
    instructions=INSTRUCTIONS,
    providers=[skills_directory_provider],
)
