"""
FastMCP WebApp
"""

from pathlib import Path
from importlib.metadata import version

from fastmcp import FastMCP
from fastmcp.skills.provider import SkillsDirectoryProvider

skills_directory = Path(__file__).parent.joinpath("skills").resolve()

skills_directory_provider = SkillsDirectoryProvider(roots=skills_directory)


mcp = FastMCP(
    name="bens-mcp-server",
    version=version("bens-mcp-server"),
    providers=[skills_directory_provider],
)
