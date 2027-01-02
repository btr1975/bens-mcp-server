"""Tests for custom Pylint checkers."""

from pathlib import Path
import sys
from types import ModuleType
from unittest.mock import Mock

import astroid

project_root = Path(__file__).parent.parent
package_paths = {
    "bens_mcp_server": project_root / "bens_mcp_server",
    "bens_mcp_server.linters": project_root / "bens_mcp_server" / "linters",
    "bens_mcp_server.linters.pylint_linters": project_root / "bens_mcp_server" / "linters" / "pylint_linters",
}
for package_name, package_path in package_paths.items():
    if package_name not in sys.modules:
        package = ModuleType(package_name)
        package.__path__ = [str(package_path)]
        sys.modules[package_name] = package

from bens_mcp_server.linters.pylint_linters.checkers.w9002_type_hints import TypeHintsChecker
from bens_mcp_server.linters.pylint_linters.checkers.w9001_no_print import NoPrintChecker
from bens_mcp_server.linters.pylint_linters.checkers.c9001_missing_returns import MissingReturnsChecker
from bens_mcp_server.linters.pylint_linters.checkers.c9002_docstring_spacing import DocstringSpacingChecker
from bens_mcp_server.linters.pylint_linters.checkers.c9003_non_rest_docstrings import NonRestDocstringsChecker
from bens_mcp_server.linters.pylint_linters.checkers.c9004_init_docstrings import InitDocstringsChecker
from bens_mcp_server.linters.pylint_linters.checkers.c9005_pydantic_model_config import (
    PydanticModelConfigChecker,
)
from bens_mcp_server.linters.pylint_linters.checkers.c9006_pydantic_fields import PydanticFieldsChecker


def _checker() -> TypeHintsChecker:
    """Create a type-hints checker with a mocked Pylint linter."""
    return TypeHintsChecker(Mock())


def test_type_hints_checker_reports_missing_argument_and_return() -> None:
    """Missing annotations should produce W9002 messages."""
    module = astroid.parse("""
def greet(name):
    return name
""")
    checker = _checker()
    checker.add_message = Mock()

    checker.visit_functiondef(module.body[0])

    assert checker.add_message.call_count == 2
    checker.add_message.assert_any_call(
        "missing-type-hint", node=module.body[0].args.args[0], args=("argument", "name")
    )
    checker.add_message.assert_any_call("missing-type-hint", node=module.body[0], args=("return value", "greet"))


def test_type_hints_checker_handles_all_argument_kinds_and_exemptions() -> None:
    """All supported argument forms should be checked while self and cls are exempt."""
    module = astroid.parse("""
def inspect(self, cls, positional_only, regular: str, *args, keyword_only, **kwargs):
    return None
""")
    checker = _checker()
    checker.add_message = Mock()

    checker.visit_functiondef(module.body[0])

    messages = [call.kwargs["args"] for call in checker.add_message.call_args_list]
    assert messages == [
        ("argument", "positional_only"),
        ("argument", "keyword_only"),
        ("argument", "args"),
        ("argument", "kwargs"),
        ("return value", "inspect"),
    ]


def test_type_hints_checker_accepts_fully_typed_function() -> None:
    """Fully annotated functions should not produce W9002 messages."""
    module = astroid.parse("""
def typed(positional_only: int, regular: str, *args: float, keyword_only: bool, **kwargs: object) -> None:
    return None
""")
    checker = _checker()
    checker.add_message = Mock()

    checker.visit_functiondef(module.body[0])

    checker.add_message.assert_not_called()


def test_type_hints_checker_checks_async_functions() -> None:
    """Async functions should be checked for missing annotations."""
    module = astroid.parse("""
async def fetch(url):
    return url
""")
    checker = _checker()
    checker.add_message = Mock()

    checker.visit_asyncfunctiondef(module.body[0])

    assert checker.add_message.call_count == 2


def test_no_print_checker_reports_print_calls_only() -> None:
    """The no-print checker should report print calls but ignore other calls."""
    module = astroid.parse("""
print("hello")
logging.info("hello")
""")
    checker = NoPrintChecker(Mock())
    checker.add_message = Mock()

    checker.visit_call(module.body[0].value)
    checker.visit_call(module.body[1].value)

    checker.add_message.assert_called_once_with("no-print", node=module.body[0].value)


def test_docstrings_checker_requires_returns_documentation() -> None:
    """Documented functions should describe their return value."""
    module = astroid.parse('''
def greet(name: str) -> str:
    """Greet someone.

    :param name: Person to greet
    """
    return name
''')
    checker = MissingReturnsChecker(Mock())
    checker.add_message = Mock()

    checker.visit_functiondef(module.body[0])

    checker.add_message.assert_called_once_with("missing-returns-doc", node=module.body[0])


def test_docstrings_checker_accepts_return_documentation_and_section_spacing() -> None:
    """Well-formed reStructuredText sections should pass."""
    module = astroid.parse('''
def greet(name: str) -> str:
    """Greet someone.

    :param name: Person to greet

    :returns: A greeting

    :raises: ValueError when the name is invalid
    """
    return name
''')
    checker = MissingReturnsChecker(Mock())
    checker.add_message = Mock()

    checker.visit_functiondef(module.body[0])

    checker.add_message.assert_not_called()


def test_docstrings_checker_reports_missing_section_spacing() -> None:
    """Adjacent reStructuredText sections should be separated by blank lines."""
    module = astroid.parse('''
def greet(name: str) -> str:
    """Greet someone.

    :param name: Person to greet
    :returns: A greeting
    """
    return name
''')
    checker = DocstringSpacingChecker(Mock())
    checker.add_message = Mock()

    checker.visit_functiondef(module.body[0])

    checker.add_message.assert_called_once_with(
        "docstring-section-spacing",
        node=module.body[0],
        args=("param", "returns"),
    )


def test_docstrings_checker_rejects_google_style_and_init_docstrings() -> None:
    """Google-style fields and __init__ docstrings should be reported."""
    module = astroid.parse('''
class Greeter:
    def __init__(self, name: str) -> None:
        """Create a greeter.

        Args:
            name: Person to greet
        """
        self.name = name
''')
    checker = InitDocstringsChecker(Mock())
    checker.add_message = Mock()

    checker.visit_functiondef(module.body[0].body[0])

    checker.add_message.assert_called_once_with("init-docstring", node=module.body[0].body[0])

    non_rest_checker = NonRestDocstringsChecker(Mock())
    non_rest_checker.add_message = Mock()

    non_rest_checker.visit_functiondef(module.body[0].body[0])

    non_rest_checker.add_message.assert_called_once_with("non-rest-docstring", node=module.body[0].body[0])

    missing_returns_checker = MissingReturnsChecker(Mock())
    missing_returns_checker.add_message = Mock()

    missing_returns_checker.visit_functiondef(module.body[0].body[0])

    missing_returns_checker.add_message.assert_called_once_with(
        "missing-returns-doc",
        node=module.body[0].body[0],
    )


def test_pydantic_model_config_checker_requires_model_config() -> None:
    """Pydantic models should define model_config."""
    module = astroid.parse("""
from pydantic import BaseModel, ConfigDict

class User(BaseModel):
    name: str

class ConfiguredUser(BaseModel):
    model_config = ConfigDict(extra="forbid")
""")
    checker = PydanticModelConfigChecker(Mock())
    checker.add_message = Mock()

    checker.visit_classdef(module.body[1])
    checker.visit_classdef(module.body[2])

    checker.add_message.assert_called_once_with(
        "missing-pydantic-model-config",
        node=module.body[1],
        args=("User",),
    )


def test_pydantic_model_config_checker_accepts_annotated_config_and_qualified_base_model() -> None:
    """Annotated model_config and qualified BaseModel references should pass."""
    module = astroid.parse("""
import pydantic

class ConfiguredUser(pydantic.BaseModel):
    model_config: pydantic.ConfigDict
""")
    checker = PydanticModelConfigChecker(Mock())
    checker.add_message = Mock()

    checker.visit_classdef(module.body[1])

    checker.add_message.assert_not_called()


def test_pydantic_fields_checker_requires_field_for_configured_fields() -> None:
    """Configured Pydantic fields should use Field."""
    module = astroid.parse("""
from typing import ClassVar
from pydantic import BaseModel, Field

class User(BaseModel):
    name: str = "anonymous"
    age: int = Field(default=0, ge=0)
    kind: ClassVar[str] = "user"
    required: str
""")
    checker = PydanticFieldsChecker(Mock())
    checker.add_message = Mock()

    checker.visit_classdef(module.body[2])

    checker.add_message.assert_called_once_with(
        "pydantic-field-required",
        node=module.body[2].body[0],
        args=("name",),
    )


def test_pydantic_fields_checker_accepts_qualified_field_call() -> None:
    """Qualified Pydantic Field calls should pass."""
    module = astroid.parse("""
import pydantic

class User(pydantic.BaseModel):
    name: str = pydantic.Field(default="anonymous")
""")
    checker = PydanticFieldsChecker(Mock())
    checker.add_message = Mock()

    checker.visit_classdef(module.body[1])

    checker.add_message.assert_not_called()
