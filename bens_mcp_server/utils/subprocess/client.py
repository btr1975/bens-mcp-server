"""
Subprocess client
"""

from typing import Optional
import asyncio
from asyncio.subprocess import Process


class _SubprocessClientCommon:
    """Protected class of common needs of using subprocess"""

    async def check_process(
        self,
        process: Process,
        allowed_exit_code: int = 0,
        allowed_exit_codes_range: list | None = None,
        return_stdout: bool = False,
    ) -> str | None:
        """Check if the process is running, and check return codes

        :param process: The process to check
        :param allowed_exit_code: The exit code to check default: 0
        :param allowed_exit_codes_range: The range of exit codes to check if supplied it should be a list of 2
                                         integers default: None
        :param return_stdout: Return the stdout of the process default: False

        :returns: Nothing or stdout

        :raises RuntimeError: If error code or range of codes are not met
        """
        stdout, stderr = await process.communicate()

        self.check_exit_code(allowed_exit_code)

        if allowed_exit_codes_range is None:
            if process.returncode != allowed_exit_code:
                raise RuntimeError(
                    f"process exited with exit code '{process.returncode}' stdout: "
                    f"'{self.get_stdout(stdout)}', stderr: '{self.get_stderr(stderr)}' "
                )

        if allowed_exit_codes_range is not None:
            self.check_exit_code_range(allowed_exit_codes_range)

            if process.returncode not in range(allowed_exit_codes_range[0], allowed_exit_codes_range[1] + 1):
                raise RuntimeError(
                    f"process exited with exit code '{process.returncode}' stdout: "
                    f"'{self.get_stdout(stdout)}', stderr: '{self.get_stderr(stderr)}' "
                )

        if return_stdout:
            return self.get_stdout(stdout)

        return None

    @staticmethod
    def check_exit_code(exit_code: int) -> None:
        """Check if an exit code is a valid exit code

        :param exit_code: The exit code to check

        :returns: Nothing it validates

        :raises RuntimeError: If error code or range of codes are not met
        """
        if not isinstance(exit_code, int):
            raise RuntimeError(f"exit_code '{exit_code}' is not an integer")

        if exit_code not in range(0, 256):
            raise RuntimeError(f"'{exit_code}' is not a valid exit code")

    def check_exit_code_range(self, allowed_exit_codes_range: Optional[list] = None) -> None:
        """Check allowed_exit_codes_range

        :param allowed_exit_codes_range: The range of exit codes to check

        :returns: Nothing it validates

        :raises RuntimeError: If error code or range of codes are not met
        """
        if allowed_exit_codes_range is not None:
            if not isinstance(allowed_exit_codes_range, list):
                raise RuntimeError("allowed_exit_codes_range is not a list")

            if len(allowed_exit_codes_range) != 2:
                raise RuntimeError("allowed_exit_codes_range is not a list of 2 items")

            self.check_exit_code(allowed_exit_codes_range[0])
            self.check_exit_code(allowed_exit_codes_range[1])

    @staticmethod
    def get_stdout(stdout: bytes) -> str | None:
        """Get the stdout of the process

        :param stdout: The stdout to get

        :returns: The stdout of the process
        """
        if stdout:
            return stdout.decode()

        return None

    @staticmethod
    def get_stderr(stderr: bytes) -> str | None:
        """Get the stderr of the process

        :param stderr: The stderr to get

        :returns: The stderr of the process
        """
        if stderr:
            return stderr.decode()

        return None


class SubprocessExecClient(_SubprocessClientCommon):
    """Run commands with subprocess using the 'exec' mode"""

    async def run_command(
        self,
        command: str,
        allowed_exit_code: int = 0,
        allowed_exit_codes_range: list | None = None,
        return_stdout: bool = False,
    ) -> str | None:
        """Run a command with subprocess using the 'exec' mode

        :param command: The command to run
        :param allowed_exit_code: The exit code to check default: 0
        :param allowed_exit_codes_range: The range of exit codes to check if supplied it should be a list of 2
                                         integers default: None
        :param return_stdout: Return the stdout of the process default: False

        :returns: Nothing or stdout

        :raises RuntimeError: If error code or range of codes are not met
        """
        self.check_exit_code(allowed_exit_code)
        self.check_exit_code_range(allowed_exit_codes_range)

        command_split = command.split()
        command_result = await asyncio.create_subprocess_exec(
            *command_split,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            shell=False,
        )

        process_result = await self.check_process(
            process=command_result,
            allowed_exit_code=allowed_exit_code,
            allowed_exit_codes_range=allowed_exit_codes_range,
            return_stdout=return_stdout,
        )

        return process_result


class SubprocessShellClient(_SubprocessClientCommon):
    """Run commands with subprocess using the 'shell' mode"""

    async def run_command(
        self,
        command: str | list,
        allowed_exit_code: int = 0,
        allowed_exit_codes_range: list | None = None,
        return_stdout: bool = False,
    ) -> str | None:
        """Run a command with subprocess using the 'shell' mode

        :param command: The command to run
        :param allowed_exit_code: The exit code to check default: 0
        :param allowed_exit_codes_range: The range of exit codes to check if supplied it should be a list of 2
                                         integers default: None
        :param return_stdout: Return the stdout of the process default: False

        :returns: Nothing or stdout

        :raises RuntimeError: If error code or range of codes are not met
        """
        self.check_exit_code(allowed_exit_code)
        self.check_exit_code_range(allowed_exit_codes_range)

        if isinstance(command, list):
            normalized_command = " ".join(command)

        else:
            normalized_command = " ".join(command.split())

        command_result = await asyncio.create_subprocess_shell(
            cmd=normalized_command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            shell=True,
        )

        process_result = await self.check_process(
            process=command_result,
            allowed_exit_code=allowed_exit_code,
            allowed_exit_codes_range=allowed_exit_codes_range,
            return_stdout=return_stdout,
        )

        return process_result
