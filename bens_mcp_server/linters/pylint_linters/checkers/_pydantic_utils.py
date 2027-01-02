"""Shared helpers for Pydantic-specific Pylint checkers."""

from astroid import nodes


def is_base_model(node: nodes.NodeNG) -> bool:
    """Return whether an AST node refers to BaseModel."""
    return (
        isinstance(node, nodes.Name)
        and node.name == "BaseModel"
    ) or (
        isinstance(node, nodes.Attribute)
        and node.attrname == "BaseModel"
    )
