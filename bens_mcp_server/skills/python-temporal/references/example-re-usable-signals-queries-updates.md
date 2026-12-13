# Example Re-Usable Signal, Queries, and Updates

```python
"""
Approval
"""

from temporalio import workflow

from temporal_private.temporal.schemas.signals import (
    InputApprovalSignal,
)


class CommonApprovalSignal:
    """Common Approval Signal"""

    def __init__(self):
        if type(self) is CommonApprovalSignal:
            raise TypeError("'CommonApprovalSignal' class cannot be instantiated directly. It must be inherited.")

        super().__init__()
        self._approval = None

    @workflow.signal(name="approval")
    def approval(self, input_data: InputApprovalSignal) -> None:
        """Approval signal

        :param input_data: Input data

        :returns: Nothing
        """
        self._approval = input_data.approve

    async def await_approval(self) -> bool:
        """Await approval

        :returns: True if approval was successful, False otherwise
        """
        workflow.logger.info("awaiting for approval")

        await workflow.wait_condition(lambda: self._approval is not None)

        if self._approval:
            workflow.logger.info("approved")
            return True

        workflow.logger.info("rejected approval")
        return False


class CommonApprovalCheckQuery:
    """Common Approval Check Query"""

    def __init__(self):
        if type(self) is CommonApprovalCheckQuery:
            raise TypeError("'CommonApprovalCheckQuery' class cannot be instantiated directly. It must be inherited.")

        super().__init__()
        self._approval_check = {}

    @workflow.query(name="approval_check")
    def get_approval_check(self) -> dict:
        """Get approval check

        :return: The pertinent information for approval
        """
        return self._approval_check
```

```python
"""
Update
"""

from temporalio import workflow
from temporal_private.temporal.schemas.updates import (
    InputCommandUpdates,
    CommandUpdatesResponse,
)


class UpdateCommands:
    """Update commands"""

    def __init__(self):
        if type(self) is UpdateCommands:
            raise TypeError("'UpdateCommands' class cannot be instantiated directly. It must be inherited.")

        super().__init__()
        self._commands: set = set()
        self._cancel: bool = False

    @workflow.update(name="update_commands")
    def update_commands(self, input_data: InputCommandUpdates) -> CommandUpdatesResponse:
        """Update commands

        :param input_data: The commands update

        :returns: The updated commands response
        """
        response = CommandUpdatesResponse()
        response.previous_commands = self._commands.copy()

        for command in input_data.add_commands:
            self._commands.add(command)

        for command in input_data.remove_commands:
            self._commands.remove(command)

        response.current_commands = self._commands.copy()

        return response

    @update_commands.validator
    def validate_update_commands(self, input_data: InputCommandUpdates) -> None:
        """Validate update commands

        :param input_data: The commands update

        :returns: Nothing

        :raises ValueError: If any commands don't start with 'show '
        """
        for command in input_data.add_commands:
            if not command.startswith("show "):
                raise ValueError("update commands must start with 'show '")

    @workflow.signal(name="cancel")
    def cancel(self) -> None:
        """Cancel the entity workflow

        :returns: Nothing
        """
        self._cancel = True

    async def await_cancel(self) -> bool:
        """Await the cancel signal

        :returns: True if canceled, or False if not canceled
        """
        workflow.logger.info("checking cancel")

        if self._cancel:
            workflow.logger.info("canceled")
            return True

        workflow.logger.info("not canceled")
        return False
```
