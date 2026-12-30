"""Tests for the MCP skill tools."""

from types import SimpleNamespace

import pytest

from bens_mcp_server.routers.tools import skills_tools


class ResourceContext:
    """Context that returns configured MCP resources."""

    def __init__(self, resources: list[SimpleNamespace]) -> None:
        self.resources = resources

    async def list_resources(self) -> list[SimpleNamespace]:
        """Return the configured resources."""
        return self.resources


class ContentContext:
    """Context that returns configured resource contents."""

    def __init__(self, contents: list[SimpleNamespace]) -> None:
        self.contents = contents

    async def read_resource(self, uri: str) -> SimpleNamespace:
        """Return contents for a resource URI."""
        return SimpleNamespace(contents=self.contents)


@pytest.mark.asyncio
async def test_list_skills_filters_skill_resources() -> None:
    """Only skill resources should be returned."""
    context = ResourceContext(
        [
            SimpleNamespace(uri="skill://one/SKILL.md", name="one", description="First"),
            SimpleNamespace(uri="resource://other", name="other", description="Other"),
        ]
    )

    result = await skills_tools.list_skills(context)

    assert result == [{"name": "one", "uri": "skill://one/SKILL.md", "description": "First"}]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("value", "expected"),
    [(b"skill bytes", "skill bytes"), ("skill text", "skill text"), (1, "")],
)
async def test_read_skill_content_types(value: object, expected: str) -> None:
    """Skill content should be normalized to text."""
    context = ContentContext([SimpleNamespace(content=value)])

    assert await skills_tools.read_skill("skill://one/SKILL.md", context) == expected


@pytest.mark.asyncio
async def test_read_skill_rejects_non_skill_uri() -> None:
    """Non-skill URIs should be rejected."""
    with pytest.raises(ValueError, match="skill://"):
        await skills_tools.read_skill("resource://other", ContentContext([]))


@pytest.mark.asyncio
async def test_read_all_skills_reads_each_skill(monkeypatch: pytest.MonkeyPatch) -> None:
    """All listed skill URIs should be read."""

    async def list_skills(*, ctx: object) -> list[dict[str, str]]:
        return [{"uri": "skill://one/SKILL.md"}, {"uri": "skill://two/SKILL.md"}]

    async def read_skill(uri: str, *, ctx: object) -> str:
        return uri

    monkeypatch.setattr(skills_tools, "list_skills", list_skills)
    monkeypatch.setattr(skills_tools, "read_skill", read_skill)

    assert await skills_tools.read_all_skills(object()) == [
        "skill://one/SKILL.md",
        "skill://two/SKILL.md",
    ]


@pytest.mark.asyncio
async def test_read_all_skills_returns_empty_when_no_skills(monkeypatch: pytest.MonkeyPatch) -> None:
    """No skills should produce an empty response."""

    async def list_skills(*, ctx: object) -> list[dict[str, str]]:
        return []

    monkeypatch.setattr(skills_tools, "list_skills", list_skills)

    assert await skills_tools.read_all_skills(object()) == []


@pytest.mark.asyncio
async def test_read_all_skills_rejects_missing_uri(monkeypatch: pytest.MonkeyPatch) -> None:
    """A skill without a URI should produce an explicit error."""

    async def list_skills(*, ctx: object) -> list[dict[str, str | None]]:
        return [{"uri": None}]

    monkeypatch.setattr(skills_tools, "list_skills", list_skills)

    with pytest.raises(ValueError, match="missing a URI"):
        await skills_tools.read_all_skills(object())
