"""Tests for Python standards resources and tools."""

import json

import pytest

from bens_mcp_server.routers.resources import python_standards_resources
from bens_mcp_server.routers.tools import python_standards_tools


@pytest.mark.asyncio
async def test_get_python_standards_pylint_rules_returns_mapping(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The standards resource should return mapping data."""

    async def read_json(path: str) -> dict[str, str]:
        return {"version": "test"}

    monkeypatch.setattr(python_standards_resources, "read_json_file", read_json)

    assert await python_standards_resources.get_python_standards_pylint_rules() == {"version": "test"}


@pytest.mark.asyncio
async def test_get_python_standards_pylint_rules_rejects_list(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The standards resource should reject malformed list data."""

    async def read_json(path: str) -> list[dict[str, str]]:
        return [{"invalid": "data"}]

    monkeypatch.setattr(python_standards_resources, "read_json_file", read_json)

    with pytest.raises(TypeError, match="error retrieving pylint rules"):
        await python_standards_resources.get_python_standards_pylint_rules()


class FakeShellClient:
    """Fake shell client for standards tool tests."""

    def __init__(self, result: str | None = None) -> None:
        self.result = result
        self.calls: list[dict[str, object]] = []

    async def run_command(self, **kwargs: object) -> str | None:
        """Record command execution and return configured output."""
        self.calls.append(kwargs)
        return self.result


@pytest.mark.asyncio
async def test_pylint_python_returns_violations(monkeypatch: pytest.MonkeyPatch) -> None:
    """The Pylint tool should parse JSON output."""
    client = FakeShellClient(result=json.dumps([{"message-id": "W9002"}]))
    monkeypatch.setattr(python_standards_tools, "SubprocessShellClient", lambda: client)

    result = await python_standards_tools.pylint_python("def greet(name):\n    return name\n")

    assert result == {
        "passed": True,
        "ruleset_version": "1.0.0",
        "violation_count": 1,
        "violations": [{"message-id": "W9002"}],
    }
    assert client.calls[0]["return_stdout"] is True
    assert client.calls[0]["allowed_exit_codes_range"] == [0, 28]


@pytest.mark.asyncio
async def test_pylint_python_rejects_oversized_source() -> None:
    """The Pylint tool should reject source over its size limit."""
    with pytest.raises(ValueError, match="Source code exceeds size limit"):
        await python_standards_tools.pylint_python("x" * 100_001)


@pytest.mark.asyncio
async def test_pylint_python_rejects_invalid_json(monkeypatch: pytest.MonkeyPatch) -> None:
    """The Pylint tool should reject non-JSON subprocess output."""
    monkeypatch.setattr(
        python_standards_tools,
        "SubprocessShellClient",
        lambda: FakeShellClient(result="not json"),
    )

    with pytest.raises(RuntimeError, match="Pylint execution failed"):
        await python_standards_tools.pylint_python("print('hello')")
