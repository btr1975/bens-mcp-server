"""Tests for file and subprocess utilities."""

import asyncio
import json
import sys
from pathlib import Path

import pytest

from bens_mcp_server.utils import file_read_write
from bens_mcp_server.utils.subprocess.client import (
    SubprocessExecClient,
    SubprocessShellClient,
    _SubprocessClientCommon,
)


@pytest.mark.asyncio
async def test_read_file_reads_text(tmp_path: Path) -> None:
    """read_file should return the file contents."""
    path = tmp_path / "source.txt"
    path.write_text("hello", encoding="utf-8")

    assert await file_read_write.read_file(str(path)) == "hello"


@pytest.mark.asyncio
async def test_read_file_rejects_missing_file(tmp_path: Path) -> None:
    """read_file should reject a missing file."""
    with pytest.raises(FileNotFoundError, match="file not found"):
        await file_read_write.read_file(str(tmp_path / "missing.txt"))


@pytest.mark.asyncio
async def test_yaml_file_round_trip(tmp_path: Path) -> None:
    """YAML files should be written and read."""
    path = tmp_path / "data.yaml"
    data = {"name": "bens", "items": [{"value": 1}]}

    assert await file_read_write.write_yaml_file(str(path), data) == path.resolve().as_posix()
    assert await file_read_write.read_yaml_file(str(path)) == data


@pytest.mark.asyncio
async def test_yaml_writer_rejects_existing_file_unless_disabled(tmp_path: Path) -> None:
    """The YAML writer should enforce its overwrite check."""
    path = tmp_path / "data.yaml"
    path.write_text("old: value", encoding="utf-8")

    with pytest.raises(FileNotFoundError, match="file already exists"):
        await file_read_write.write_yaml_file(str(path), {"new": "value"})

    await file_read_write.write_yaml_file(str(path), {"new": "value"}, check=False)
    assert await file_read_write.read_yaml_file(str(path)) == {"new": "value"}


@pytest.mark.asyncio
async def test_read_yaml_file_rejects_missing_file(tmp_path: Path) -> None:
    """read_yaml_file should reject a missing file."""
    with pytest.raises(FileNotFoundError, match="file not found"):
        await file_read_write.read_yaml_file(str(tmp_path / "missing.yaml"))


@pytest.mark.asyncio
async def test_json_file_round_trip(tmp_path: Path) -> None:
    """JSON files should be written and read."""
    path = tmp_path / "data.json"
    data = [{"name": "bens"}]

    assert await file_read_write.write_json_file(str(path), data) == path.resolve().as_posix()
    assert await file_read_write.read_json_file(str(path)) == data


@pytest.mark.asyncio
async def test_json_writer_rejects_existing_file_unless_disabled(tmp_path: Path) -> None:
    """The JSON writer should enforce its overwrite check."""
    path = tmp_path / "data.json"
    path.write_text("{}", encoding="utf-8")

    with pytest.raises(FileNotFoundError, match="file already exists"):
        await file_read_write.write_json_file(str(path), {"new": "value"})

    await file_read_write.write_json_file(str(path), {"new": "value"}, check=False)
    assert json.loads(path.read_text(encoding="utf-8")) == {"new": "value"}


@pytest.mark.asyncio
async def test_read_json_file_rejects_missing_file(tmp_path: Path) -> None:
    """read_json_file should reject a missing file."""
    with pytest.raises(FileNotFoundError, match="file not found"):
        await file_read_write.read_json_file(str(tmp_path / "missing.json"))


def test_subprocess_output_helpers() -> None:
    """Subprocess output helpers should decode bytes and preserve empty output."""
    assert _SubprocessClientCommon.get_stdout(b"out") == "out"
    assert _SubprocessClientCommon.get_stderr(b"err") == "err"
    assert _SubprocessClientCommon.get_stdout(b"") is None
    assert _SubprocessClientCommon.get_stderr(b"") is None


@pytest.mark.parametrize("exit_code", [0, 255])
def test_check_exit_code_accepts_valid_codes(exit_code: int) -> None:
    """Valid process exit codes should be accepted."""
    _SubprocessClientCommon.check_exit_code(exit_code)


@pytest.mark.parametrize(
    ("exit_code", "message"),
    [("0", "not an integer"), (-1, "not a valid exit code"), (256, "not a valid exit code")],
)
def test_check_exit_code_rejects_invalid_codes(exit_code: object, message: str) -> None:
    """Invalid process exit codes should be rejected."""
    with pytest.raises(RuntimeError, match=message):
        _SubprocessClientCommon.check_exit_code(exit_code)  # type: ignore[arg-type]


def test_check_exit_code_range_validates_input() -> None:
    """Exit-code ranges should require two valid integers."""
    client = _SubprocessClientCommon()
    client.check_exit_code_range()
    client.check_exit_code_range([0, 2])

    with pytest.raises(RuntimeError, match="not a list"):
        client.check_exit_code_range((0, 2))  # type: ignore[arg-type]
    with pytest.raises(RuntimeError, match="list of 2"):
        client.check_exit_code_range([0])
    with pytest.raises(RuntimeError, match="not an integer"):
        client.check_exit_code_range(["0", 2])  # type: ignore[list-item]


class FakeProcess:
    """Minimal process double for subprocess client tests."""

    def __init__(self, returncode: int, stdout: bytes = b"", stderr: bytes = b"") -> None:
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr

    async def communicate(self) -> tuple[bytes, bytes]:
        """Return configured process output."""
        return self.stdout, self.stderr


@pytest.mark.asyncio
async def test_check_process_success_and_stdout() -> None:
    """Successful processes should optionally return stdout."""
    client = _SubprocessClientCommon()

    assert await client.check_process(FakeProcess(0, b"output"), return_stdout=True) == "output"
    assert await client.check_process(FakeProcess(0)) is None
    assert await client.check_process(FakeProcess(2), allowed_exit_codes_range=[1, 2]) is None


@pytest.mark.asyncio
async def test_check_process_rejects_unexpected_exit_codes() -> None:
    """Unexpected process exit codes should raise clear errors."""
    client = _SubprocessClientCommon()

    with pytest.raises(RuntimeError, match="process exited with exit code '1'"):
        await client.check_process(FakeProcess(1, b"out", b"err"))

    with pytest.raises(RuntimeError, match="process exited with exit code '3'"):
        await client.check_process(FakeProcess(3), allowed_exit_codes_range=[0, 2])


@pytest.mark.asyncio
async def test_exec_client_runs_command(monkeypatch: pytest.MonkeyPatch) -> None:
    """The exec client should split and execute a command."""
    calls: list[tuple[object, ...]] = []

    async def create_process(*command: object, **kwargs: object) -> FakeProcess:
        calls.append(command)
        return FakeProcess(0, b"ok")

    monkeypatch.setattr(asyncio, "create_subprocess_exec", create_process)

    result = await SubprocessExecClient().run_command("echo hello", return_stdout=True)

    assert result == "ok"
    assert calls == [("echo", "hello")]


@pytest.mark.asyncio
async def test_shell_client_runs_string_and_list_commands(monkeypatch: pytest.MonkeyPatch) -> None:
    """The shell client should normalize string and list commands."""
    calls: list[str] = []

    async def create_process(*, cmd: str, **kwargs: object) -> FakeProcess:
        calls.append(cmd)
        return FakeProcess(0, b"ok")

    monkeypatch.setattr(asyncio, "create_subprocess_shell", create_process)
    client = SubprocessShellClient()

    assert await client.run_command(" echo   hello ", return_stdout=True) == "ok"
    assert await client.run_command(["echo", "hello"]) is None
    assert calls == ["echo hello", "echo hello"]
