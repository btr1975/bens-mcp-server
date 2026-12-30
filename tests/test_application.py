"""Tests for the MCP application helpers."""

import sys
from types import SimpleNamespace

import pytest

from bens_mcp_server import bens_mcp_server_cli
from bens_mcp_server.routers.prompts.prompts import ask_about_topic, setup_mcp_skills


def test_prompt() -> None:
    """The prompt handler should return its configured message."""
    assert ask_about_topic("testing") == "Can you please explain the concept of 'testing'?"


def test_setup_mcp() -> None:
    """The setup prompt should describe the configured MCP server."""
    prompt = setup_mcp_skills()

    assert "List the skills available using tool: list-skills" in prompt
    assert "Instructions:" in prompt


def test_cli_argument_parser() -> None:
    """The CLI parser should support HTTP and stdio commands."""
    parser = bens_mcp_server_cli.cli_argument_parser()

    http_args = parser.parse_args(["http", "--port", "8080"])
    stdio_args = parser.parse_args(["stdio"])

    assert http_args.which_sub == "http"
    assert http_args.bind == "127.0.0.1"
    assert http_args.port == "8080"
    assert stdio_args.which_sub == "stdio"


def test_cli_runs_http(monkeypatch: pytest.MonkeyPatch) -> None:
    """The CLI should start the HTTP transport with parsed arguments."""
    calls: list[tuple[str, str, int]] = []

    def run(app: str, host: str, port: int) -> None:
        calls.append((app, host, port))

    monkeypatch.setattr(bens_mcp_server_cli.uvicorn, "run", run)
    monkeypatch.setattr(sys, "argv", ["bens-mcp-server-cli", "http", "-b", "0.0.0.0", "-p", "8080"])

    bens_mcp_server_cli.cli()

    assert calls == [("bens_mcp_server:web_app", "0.0.0.0", 8080)]


def test_cli_runs_stdio(monkeypatch: pytest.MonkeyPatch) -> None:
    """The CLI should start the stdio transport."""
    calls: list[bool] = []
    monkeypatch.setattr(bens_mcp_server_cli.mcp, "run", lambda: calls.append(True))
    monkeypatch.setattr(sys, "argv", ["bens-mcp-server-cli", "stdio"])

    bens_mcp_server_cli.cli()

    assert calls == [True]


@pytest.mark.parametrize(
    "error",
    [AttributeError("missing"), FileNotFoundError("missing"), FileExistsError("exists"), RuntimeError("failed")],
)
def test_cli_handles_expected_errors(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    error: Exception,
) -> None:
    """CLI errors should be reported and followed by parser help."""
    parser = bens_mcp_server_cli.cli_argument_parser()

    def parse_args() -> SimpleNamespace:
        raise error

    monkeypatch.setattr(parser, "parse_args", parse_args)
    monkeypatch.setattr(bens_mcp_server_cli, "cli_argument_parser", lambda: parser)

    bens_mcp_server_cli.cli()

    output = capsys.readouterr().out
    assert str(error) in output
    assert "usage:" in output
