"""
Python standards tools
"""

from pathlib import Path
import sys
import json
import shutil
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

_EXCLUDED_DIRECTORY_NAMES = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "env",
    "venv",
}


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


@router.tool(
    name="pylint-python-location",
    title="Run pylint on Python code in a location",
    version="1.0.0",
    tags={"python"},
)
async def pylint_python_location(location: str) -> dict:
    """Validate Python files in a directory against pylint rules.

    :param location: Directory containing Python code to validate

    :returns: The results of pylint validation

    :raises FileNotFoundError: If the location does not exist
    :raises NotADirectoryError: If the location is not a directory
    """
    source_directory = Path(location).expanduser().resolve()
    if not source_directory.exists():
        raise FileNotFoundError(f"Location not found: '{source_directory}'")
    if not source_directory.is_dir():
        raise NotADirectoryError(f"Location is not a directory: '{source_directory}'")

    thing = SubprocessShellClient()

    with tempfile.TemporaryDirectory() as directory:
        copied_directory = Path(directory).joinpath(source_directory.name)
        shutil.copytree(
            source_directory,
            copied_directory,
            ignore=shutil.ignore_patterns(*_EXCLUDED_DIRECTORY_NAMES),
        )

        pylintrc = python_standards_directory.joinpath("pylint_rules").joinpath("pylintrc").resolve()
        command = [
            sys.executable,
            "-m",
            "pylint",
            "--load-plugins=bens_mcp_server.linters.pylint_linters",
            f"--rcfile={pylintrc.as_posix()}",
            "--output-format=json",
            copied_directory.as_posix(),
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
