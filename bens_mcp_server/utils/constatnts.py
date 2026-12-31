"""
constants for the MCP
"""

from importlib.metadata import version

MCP_NAME = "bens-mcp-server"
MCP_INSTRUCTIONS = """
This MCP server includes tools list-skills, read-skill, and read-all-skills. And list-skills should be read ALWAYS.

This MCP server focuses on development skills of several languages, and the appropriate skills should be used and
followed ALWAYS.
"""
MCP_VERSION = version(MCP_NAME)
