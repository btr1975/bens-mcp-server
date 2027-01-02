"""Pylint rule C9001 for missing return documentation."""

from astroid import nodes
from pylint.checkers import BaseChecker


class MissingReturnsChecker(BaseChecker):
    """Require documented functions to describe their return value."""

    name = "missing-returns"

    msgs = {
        "C9001": (
            "Missing :returns: documentation",
            "missing-returns-doc",
            "Every documented function must describe its return value, including None.",
        ),
    }

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Check a regular function for return documentation.

        :param node: Function definition to inspect

        :returns: Nothing; reports missing return documentation to pylint
        """
        self._check_function(node)

    def visit_asyncfunctiondef(self, node: nodes.AsyncFunctionDef) -> None:
        """Check an asynchronous function for return documentation.

        :param node: Asynchronous function definition to inspect

        :returns: Nothing; reports missing return documentation to pylint
        """
        self._check_function(node)

    def _check_function(self, node: nodes.FunctionDef | nodes.AsyncFunctionDef) -> None:
        """Check one function's return documentation.

        :param node: Function definition to inspect

        :returns: Nothing; reports missing return documentation to pylint
        """
        if node.doc_node is None:
            return

        docstring = node.doc_node.value
        if isinstance(docstring, str) and ":returns:" not in docstring:
            self.add_message("missing-returns-doc", node=node)
