"""
init for pylint linters
"""

from pylint.lint import PyLinter

from .checkers.w9001_no_print import NoPrintChecker


def register(linter: PyLinter) -> None:
    linter.register_checker(NoPrintChecker(linter))
