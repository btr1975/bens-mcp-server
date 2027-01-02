"""Pylint rule C9005 for Pydantic model configuration."""

from astroid import nodes
from pylint.checkers import BaseChecker

from bens_mcp_server.linters.pylint_linters.checkers._pydantic_utils import is_base_model


class PydanticModelConfigChecker(BaseChecker):
    """Require Pydantic models to define model_config."""

    name = "pydantic-model-config"

    msgs = {
        "C9005": (
            "Pydantic model '%s' must define model_config",
            "missing-pydantic-model-config",
            "Pydantic models should explicitly define model_config.",
        ),
    }

    def visit_classdef(self, node: nodes.ClassDef) -> None:
        """Check Pydantic model classes for model_config."""
        if not any(is_base_model(base) for base in node.bases):
            return

        if not any(self._defines_model_config(statement) for statement in node.body):
            self.add_message("missing-pydantic-model-config", node=node, args=(node.name,))

    @staticmethod
    def _defines_model_config(node: nodes.NodeNG) -> bool:
        if isinstance(node, nodes.Assign):
            targets = node.targets
        elif isinstance(node, nodes.AnnAssign):
            targets = [node.target]
        else:
            return False

        return any(
            isinstance(target, nodes.AssignName) and target.name == "model_config"
            for target in targets
        )
