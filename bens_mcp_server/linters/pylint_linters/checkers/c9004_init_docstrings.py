"""Pylint rule C9004 for docstrings on __init__ methods."""

from astroid import nodes
from pylint.checkers import BaseChecker


class InitDocstringsChecker(BaseChecker):
    """Disallow docstrings on class __init__ methods."""

    name = "init-docstrings"

    msgs = {
        "C9004": (
            "__init__ should not have a docstring",
            "init-docstring",
            "Class __init__ methods should not contain docstrings.",
        ),
    }

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Check a regular function for an __init__ docstring.

        :param node: Function definition to inspect

        :returns: Nothing; reports an __init__ docstring to pylint
        """
        self._check_function(node)

    def visit_asyncfunctiondef(self, node: nodes.AsyncFunctionDef) -> None:
        """Check an asynchronous function for an __init__ docstring.

        :param node: Asynchronous function definition to inspect

        :returns: Nothing; reports an __init__ docstring to pylint
        """
        self._check_function(node)

    def _check_function(self, node: nodes.FunctionDef | nodes.AsyncFunctionDef) -> None:
        """Check one function for a forbidden __init__ docstring.

        :param node: Function definition to inspect

        :returns: Nothing; reports an __init__ docstring to pylint
        """
        if node.name == "__init__" and node.doc_node is not None:
            self.add_message("init-docstring", node=node)
