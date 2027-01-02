"""
init for pylint linters
"""

from pylint.lint import PyLinter

from .checkers.w9001_no_print import NoPrintChecker
from .checkers.w9002_type_hints import TypeHintsChecker


def register(linter: PyLinter) -> None:
    """Register custom Pylint checkers.

    :param linter: Pylint instance receiving the custom checkers

    :returns: Nothing; registers the custom checkers with pylint
    """
    linter.register_checker(NoPrintChecker(linter))
    linter.register_checker(TypeHintsChecker(linter))
