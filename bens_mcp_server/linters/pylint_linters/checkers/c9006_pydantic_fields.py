"""Pylint rule C9006 for Pydantic field declarations."""

from astroid import nodes
from pylint.checkers import BaseChecker

from bens_mcp_server.linters.pylint_linters.checkers._pydantic_utils import is_base_model


class PydanticFieldsChecker(BaseChecker):
    """Require Field for configured Pydantic model fields."""

    name = "pydantic-fields"

    msgs = {
        "C9006": (
            "Pydantic field '%s' should use Field(...)",
            "pydantic-field-required",
            "Configured Pydantic model fields should use Field.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        """Check configured fields on Pydantic model classes."""
        if not any(is_base_model(base) for base in node.bases):
            return

        for statement in node.body:
            if not isinstance(statement, nodes.AnnAssign) or statement.value is None:
                continue
            if not isinstance(statement.target, nodes.AssignName):
                continue
            if statement.target.name.startswith("_") or self._is_class_var(statement.annotation):
                continue
            if not self._is_field_call(statement.value):
                self.add_message(
                    "pydantic-field-required",
                    node=statement,
                    args=(statement.target.name,),
                )

    @staticmethod
    def _is_class_var(node: nodes.NodeNG | None) -> bool:
        if isinstance(node, nodes.Name):
            return node.name == "ClassVar"
        return (
            isinstance(node, nodes.Subscript)
            and isinstance(node.value, nodes.Name)
            and node.value.name == "ClassVar"
        )

    @staticmethod
    def _is_field_call(node: nodes.NodeNG) -> bool:
        return (
            isinstance(node, nodes.Call)
            and (
                isinstance(node.func, nodes.Name)
                and node.func.name == "Field"
                or isinstance(node.func, nodes.Attribute)
                and node.func.attrname == "Field"
            )
        )
