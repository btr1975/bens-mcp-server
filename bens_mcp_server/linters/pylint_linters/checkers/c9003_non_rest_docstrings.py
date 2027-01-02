"""Pylint rule C9003 for non-reStructuredText docstrings."""

import re

from astroid import nodes
from pylint.checkers import BaseChecker


class NonRestDocstringsChecker(BaseChecker):
    """Require reStructuredText-style docstring sections."""

    name = "non-rest-docstrings"

    msgs = {
        "C9003": (
            "Docstring must use reStructuredText fields",
            "non-rest-docstring",
            "Docstrings must use reStructuredText fields such as :param:, :returns:, and :raises:.",
        ),
    }

    _google_section_pattern = re.compile(r"^\s*(Args?|Arguments?|Returns?|Raises?):\s*$")

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Check a regular function docstring format.

        :param node: Function definition to inspect

        :returns: Nothing; reports non-reStructuredText docstrings to pylint
        """
        self._check_function(node)

    def visit_asyncfunctiondef(self, node: nodes.AsyncFunctionDef) -> None:
        """Check an asynchronous function docstring format.

        :param node: Asynchronous function definition to inspect

        :returns: Nothing; reports non-reStructuredText docstrings to pylint
        """
        self._check_function(node)

    def _check_function(self, node: nodes.FunctionDef | nodes.AsyncFunctionDef) -> None:
        """Check one function's docstring for Google-style sections.

        :param node: Function definition to inspect

        :returns: Nothing; reports non-reStructuredText docstrings to pylint
        """
        if node.doc_node is None or not isinstance(node.doc_node.value, str):
            return

        if any(self._google_section_pattern.match(line) for line in node.doc_node.value.splitlines()):
            self.add_message("non-rest-docstring", node=node)
