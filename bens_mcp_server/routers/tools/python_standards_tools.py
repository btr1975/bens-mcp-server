"""
Python standards tools
"""

from pathlib import Path
import sys
import json
import tempfile
from fastmcp import FastMCP
from bens_mcp_server.utils.subprocess import SubprocessShellClient
from bens_mcp_server.utils.logging import get_application_child_logger

LOGGER = get_application_child_logger(name=__name__)

python_pylint_linters_directory = (
    Path(__file__).parent.parent.parent.joinpath("linters").joinpath("pylint_linters").resolve()
)
python_standards_directory = Path(__file__).parent.parent.parent.joinpath("standards").joinpath("python").resolve()

router = FastMCP(name="python-standards-tools")


@router.tool(
    name="pylint-python",
    title="Run pylint on python code",
    version="1.0.0",
    tags={"python"},
)
async def pylint_python(code: str) -> dict:
    """Validate Python code against pylint rules.

    :param code: Python code to validate

    :returns: The results of pylint validation
    """
    if len(code.encode("utf-8")) > 100_000:
        raise ValueError("Source code exceeds size limit")

    thing = SubprocessShellClient()

    with tempfile.TemporaryDirectory() as directory:
        file = Path(directory).joinpath("source.py")
        file.write_text(code, encoding="utf-8")

        pylintrc = python_standards_directory.joinpath("pylint_rules").joinpath("pylintrc").resolve()
        command = [
            sys.executable,
            "-m",
            "pylint",
            "--load-plugins=bens_mcp_server.linters.pylint_linters",
            f"--rcfile={pylintrc.as_posix()}",
            "--output-format=json",
            file.as_posix(),
        ]

        result = await thing.run_command(command=command, return_stdout=True, allowed_exit_codes_range=[0, 28])

        try:
            violations = json.loads(result)
        except json.JSONDecodeError as error:
            raise RuntimeError("Pylint execution failed") from error

        return {
            "passed": True,
            "ruleset_version": "1.0.0",
            "violation_count": len(violations),
            "violations": violations,
        }
