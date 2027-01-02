"""
Custom pylint rule W9001
"""

from astroid import nodes
from pylint.checkers import BaseChecker


class NoPrintChecker(BaseChecker):
    """Pylint rule W9001"""

    name = "no-print"

    msgs = {
        "W9001": (
            "Use logging instead of print()",
            "no-print",
            "Application code should use structured logging.",
        ),
    }

    def visit_call(self, node: nodes.Call) -> None:
        if isinstance(node.func, nodes.Name) and node.func.name == "print":
            self.add_message("no-print", node=node)
