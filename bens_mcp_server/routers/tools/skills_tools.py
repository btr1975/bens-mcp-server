"""
tools to lookup skills
"""

from pathlib import Path
from fastmcp import Context, FastMCP
from fastmcp.skills.provider import SkillsDirectoryProvider
from bens_mcp_server.utils.logging import get_application_child_logger

LOGGER = get_application_child_logger(name=__name__)

skills_directory = Path(__file__).parent.parent.parent.joinpath("skills").resolve()

skills_directory_provider = SkillsDirectoryProvider(roots=skills_directory)

router = FastMCP(name="skills-tools", providers=[skills_directory_provider])


@router.tool(
    name="list-skills",
    title="List all available skills on this MCP",
    version="1.0.0",
    tags={"skills"},
)
async def list_skills(ctx: Context) -> list[dict[str, str | None]]:
    """List all available agent skills and their resource URIs.

    :param ctx: FastMCP context

    :returns: list of skills
    """
    LOGGER.info("Listing skills")

    resources = await ctx.list_resources()
    skills = []

    for res in resources:
        uri = str(res.uri)
        if uri.startswith("skill://") and uri.endswith("/SKILL.md"):
            skills.append(
                {
                    "name": res.name,
                    "uri": uri,
                    "description": res.description,
                }
            )

    return skills


@router.tool(
    name="read-skill",
    title="Read the full contents of a skill on this MCP",
    version="1.0.0",
    tags={"skills"},
)
async def read_skill(uri: str, ctx: Context) -> str:
    """Read the full contents of a skill file (such as SKILL.md) by its skill:// URI.

    :param uri: The skill URI
    :param ctx: FastMCP context

    :returns: The data

    :raises: ValueError: If the URI does not start with skill://
    """
    LOGGER.info("Reading skill %s", uri)

    if not uri.startswith("skill://"):
        raise ValueError("URI must start with skill://")

    result = await ctx.read_resource(uri)

    response = ""

    for result_contents in result.contents:
        if hasattr(result_contents, "content"):
            this_content = result_contents.content

            if isinstance(this_content, bytes):
                content = this_content.decode()

            elif isinstance(this_content, str):
                content = this_content

            else:
                content = ""

            response = content

    return response


@router.tool(
    name="read-all-skills",
    title="Read the full contents of all skills on this MCP",
    version="1.0.0",
    tags={"skills"},
)
async def read_all_skills(ctx: Context) -> list[str]:
    """Read the full contents of all skills on this MCP

    :param ctx: FastMCP context

    :returns: The data

    :raises: ValueError: If the URI does not start with skill://
    """
    LOGGER.info("Reading all skills")

    responses: list[str] = []
    skills_resources = await list_skills(ctx=ctx)

    if not skills_resources:
        return responses

    for skill in skills_resources:
        skill_uri = skill.get("uri")
        if skill_uri is None:
            raise ValueError("Skill resource is missing a URI")

        response = await read_skill(uri=skill_uri, ctx=ctx)

        responses.append(response)

    return responses
