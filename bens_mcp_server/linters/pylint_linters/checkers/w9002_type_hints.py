"""
Custom pylint rule W9002 for missing type hints.
"""

from astroid import nodes
from pylint.checkers import BaseChecker


class TypeHintsChecker(BaseChecker):
    """Pylint rule W9002."""

    name = "type-hints"

    msgs = {
        "W9002": (
            "Missing type hint for %s '%s'",
            "missing-type-hint",
            "Function arguments and return values should use type hints.",
        ),
    }

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Check a regular function definition.

        :param node: Function definition to inspect

        :returns: Nothing; reports missing type hints to pylint
        """
        self._check_function(node)

    def visit_asyncfunctiondef(self, node: nodes.AsyncFunctionDef) -> None:
        """Check an asynchronous function definition.

        :param node: Asynchronous function definition to inspect

        :returns: Nothing; reports missing type hints to pylint
        """
        self._check_function(node)

    def _check_function(self, node: nodes.FunctionDef | nodes.AsyncFunctionDef) -> None:
        """Check function arguments and return values for type hints.

        :param node: Function definition to inspect

        :returns: Nothing; reports missing type hints to pylint
        """
        arguments = [
            *zip(
                getattr(node.args, "posonlyargs", []),
                getattr(node.args, "posonlyargs_annotations", []),
            ),
            *zip(node.args.args, node.args.annotations),
            *zip(node.args.kwonlyargs, node.args.kwonlyargs_annotations),
        ]

        if node.args.vararg is not None:
            arguments.append((node.args.vararg, node.args.varargannotation))

        if node.args.kwarg is not None:
            arguments.append((node.args.kwarg, node.args.kwargannotation))

        for argument, annotation in arguments:
            argument_name = argument.name if isinstance(argument, nodes.AssignName) else argument
            if argument_name in {"self", "cls"}:
                continue

            if annotation is None:
                self.add_message(
                    "missing-type-hint",
                    node=argument if isinstance(argument, nodes.AssignName) else node,
                    args=("argument", argument_name),
                )

        if node.returns is None:
            self.add_message(
                "missing-type-hint",
                node=node,
                args=("return value", node.name),
            )
