"""
init for pylint linters
"""

from pylint.lint import PyLinter

from .checkers.c9001_missing_returns import MissingReturnsChecker
from .checkers.c9002_docstring_spacing import DocstringSpacingChecker
from .checkers.c9003_non_rest_docstrings import NonRestDocstringsChecker
from .checkers.c9004_init_docstrings import InitDocstringsChecker
from .checkers.c9005_pydantic_model_config import PydanticModelConfigChecker
from .checkers.c9006_pydantic_fields import PydanticFieldsChecker
from .checkers.w9001_no_print import NoPrintChecker
from .checkers.w9002_type_hints import TypeHintsChecker


def register(linter: PyLinter) -> None:
    """Register custom Pylint checkers.

    :param linter: Pylint instance receiving the custom checkers

    :returns: Nothing; registers the custom checkers with pylint
    """
    linter.register_checker(MissingReturnsChecker(linter))
    linter.register_checker(DocstringSpacingChecker(linter))
    linter.register_checker(NonRestDocstringsChecker(linter))
    linter.register_checker(InitDocstringsChecker(linter))
    linter.register_checker(PydanticModelConfigChecker(linter))
    linter.register_checker(PydanticFieldsChecker(linter))
    linter.register_checker(NoPrintChecker(linter))
    linter.register_checker(TypeHintsChecker(linter))
