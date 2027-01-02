"""
Resources for Python standards
"""

from pathlib import Path
import json
from fastmcp import FastMCP
from bens_mcp_server.utils.file_read_write import read_json_file
from bens_mcp_server.utils.logging import get_application_child_logger

LOGGER = get_application_child_logger(name=__name__)

router = FastMCP(name="python-standards-resources")

python_standards_directory = Path(__file__).parent.parent.parent.joinpath("standards").joinpath("python").resolve()


@router.resource(
    uri="standards://python/pylint-rules",
    name="python-standards-pylint-rules",
    version="1.0.0",
    tags={"python", "pylint"},
)
async def get_python_standards_pylint_rules() -> dict:
    """Return Python standards pylint rules.

    :returns: Python standards pylint rules
    """
    pylint_rules = python_standards_directory.joinpath("pylint_rules").joinpath("rules.json").resolve()
    data = await read_json_file(pylint_rules.as_posix())

    if isinstance(data, list):
        raise TypeError("error retrieving pylint rules")

    return data
