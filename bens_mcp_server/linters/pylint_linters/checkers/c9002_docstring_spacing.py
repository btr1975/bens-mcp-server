"""Pylint rule C9002 for docstring section spacing."""

import re

from astroid import nodes
from pylint.checkers import BaseChecker


class DocstringSpacingChecker(BaseChecker):
    """Require blank lines between reStructuredText docstring sections."""

    name = "docstring-spacing"

    msgs = {
        "C9002": (
            "Missing blank line between :%s: and :%s: sections",
            "docstring-section-spacing",
            "reStructuredText docstring sections must be separated by one blank line.",
        ),
    }

    _field_pattern = re.compile(r"^\s*:(param|returns|raises)\b")

    def visit_functiondef(self, node: nodes.FunctionDef) -> None:
        """Check spacing in a regular function docstring.

        :param node: Function definition to inspect

        :returns: Nothing; reports missing section spacing to pylint
        """
        self._check_function(node)

    def visit_asyncfunctiondef(self, node: nodes.AsyncFunctionDef) -> None:
        """Check spacing in an asynchronous function docstring.

        :param node: Asynchronous function definition to inspect

        :returns: Nothing; reports missing section spacing to pylint
        """
        self._check_function(node)

    def _check_function(self, node: nodes.FunctionDef | nodes.AsyncFunctionDef) -> None:
        """Check blank lines between a function's docstring sections.

        :param node: Function definition to inspect

        :returns: Nothing; reports missing section spacing to pylint
        """
        if node.doc_node is None or not isinstance(node.doc_node.value, str):
            return

        lines = node.doc_node.value.splitlines()
        fields = [
            (index, match.group(1))
            for index, line in enumerate(lines)
            if (match := self._field_pattern.match(line)) is not None
        ]

        for (previous_index, previous_field), (current_index, current_field) in zip(fields, fields[1:]):
            if previous_field == current_field:
                continue
            if any(not line.strip() for line in lines[previous_index + 1 : current_index]):
                continue
            self.add_message(
                "docstring-section-spacing",
                node=node,
                args=(previous_field, current_field),
            )
