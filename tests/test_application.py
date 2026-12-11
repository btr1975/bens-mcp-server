"""Tests for the MCP application helpers."""

import sys
from types import SimpleNamespace

import pytest

from bens_mcp_server import bens_mcp_server_cli
from bens_mcp_server.routers.prompts.prompts import ask_about_topic
from bens_mcp_server.routers.resources.resources import get_greeting


def test_prompt_and_resource() -> None:
    """Prompt and resource handlers should return their configured messages."""
    assert ask_about_topic("testing") == "Can you please explain the concept of 'testing'?"
    assert get_greeting() == "Hello from FastMCP Resources!"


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


def test_cli_handles_missing_file(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Expected file errors should be reported without escaping the CLI."""

    class Parser:
        def parse_args(self) -> SimpleNamespace:
            raise FileNotFoundError("missing")

        def print_help(self) -> None:
            print("help")

    monkeypatch.setattr(bens_mcp_server_cli, "cli_argument_parser", lambda: Parser())

    bens_mcp_server_cli.cli()

    output = capsys.readouterr().out
    assert "missing" in output
