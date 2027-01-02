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
