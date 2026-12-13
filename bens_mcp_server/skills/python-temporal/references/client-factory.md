# Basic Client Factory

```python
"""
Client factory
"""

from typing import Sequence, Any, Literal
import inspect
from concurrent.futures import ThreadPoolExecutor
import logging
from enum import Enum

from temporalio.client import Client
from temporalio.client import WorkflowExecution, WorkflowHandle
from temporalio.worker import Worker
from temporalio.common import _arg_unset
from temporalio.contrib.pydantic import pydantic_data_converter


class ExecutionStatus(str, Enum):
    """Execution status Enumeration"""

    CANCELED = "Canceled"
    COMPLETED = "Completed"
    CONTINUED_AS_NEW = "ContinuedAsNew"
    FAILED = "Failed"
    PAUSED = "Paused"
    RUNNING = "Running"
    TERMINATED = "Terminated"
    TIMED_OUT = "TimedOut"


class BasicClientFactory:
    """Basic client factory

    :param host: The Temporal host
    :param port: The Temporal hosts port
    :param namespace: The Temporal namespace

    :return: Nothing
    """

    def __init__(self, host: str, port: str | int, namespace: str) -> None:
        self._host = host
        self._port = port
        self._namespace = namespace
        self._client_id = None
        self._client: Client | None = None

    @classmethod
    def create(cls, host: str, port: int, namespace: str = "default") -> "BasicClientFactory":
        """Create a basic client

        :param host: The Temporal host
        :param port: The Temporal hosts port
        :param namespace: The Temporal namespace

        :return: BasicClientFactory
        """
        return cls(host=host, port=port, namespace=namespace)

    async def get_client(self) -> Client:
        """Get the client

        :return: The Temporal client

        :raises RuntimeError: If no client is instantiated
        """
        if self._client is None:
            client = await Client.connect(
                target_host=f"{self._host}:{self._port}",
                namespace=self._namespace,
                data_converter=pydantic_data_converter,
            )

            self._client = client
            self._client_id = client.identity

        if self._client is None:
            raise RuntimeError("client has not been instantiated properly")

        return self._client

    async def get_worker(self, task_queue: str, workflows: Sequence[type], activities: Sequence[Any]) -> Worker:
        """Get the worker

        :param task_queue: Temporal task queue name
        :param workflows: Temporal workflows the worker will work
        :param activities: Temporal activities the worker will use

        :return: The Temporal Worker
        """
        client = await self.get_client()

        logging.basicConfig(level=logging.INFO)
        if all(inspect.iscoroutinefunction(activity) for activity in activities):
            logging.info("Using Async Worker ... Client ID: %s", self._client_id)
            worker = Worker(
                client=client,
                task_queue=task_queue,
                workflows=workflows,
                activities=activities,
            )

        else:
            logging.info("Using ThreadPoolExecutor Worker ... Client ID: %s", self._client_id)
            worker = Worker(
                client=client,
                task_queue=task_queue,
                workflows=workflows,
                activities=activities,
                activity_executor=ThreadPoolExecutor(max_workers=50),
            )

        return worker

    async def get_nexus_worker(
        self,
        task_queue: str,
        workflows: Sequence[type],
        activities: Sequence[Any],
        nexus_service_handlers: Sequence[Any],
    ) -> Worker:
        """Get the worker

        :param task_queue: Temporal task queue name
        :param workflows: Temporal workflows the worker will work
        :param activities: Temporal activities the worker will use
        :param nexus_service_handlers: Temporal Nexus service handlers this worker will use

        :return: The Temporal Nexus Worker
        """
        client = await self.get_client()

        logging.basicConfig(level=logging.INFO)

        logging.info("Starting Nexus Worker ... Client ID: %s", self._client_id)
        worker = Worker(
            client=client,
            task_queue=task_queue,
            workflows=workflows,
            activities=activities,
            nexus_service_handlers=nexus_service_handlers,
        )

        return worker

    async def get_workflow_handle(self, workflow_id: str, run_id: str | None = None) -> WorkflowHandle:
        """Get a workflow handler

        :param workflow_id: The workflow id
        :param run_id: The run id default: None

        :returns: The workflow handle
        """
        client = await self.get_client()

        handle = client.get_workflow_handle(workflow_id=workflow_id, run_id=run_id)

        return handle

    async def get_query(
        self, workflow_id: str, query: str, run_id: str | None = None, args: dict | None = None
    ) -> dict:
        """Get query data

        :param workflow_id: The workflow id
        :param query: The query "name"
        :param run_id: The run id default: None
        :param args: The query args default: None

        :returns: The result
        """
        handle = await self.get_workflow_handle(workflow_id=workflow_id, run_id=run_id)

        if args is None:
            arg = _arg_unset

        else:
            arg = args

        result = await handle.query(query=query, arg=arg)

        return result

    async def get_result(self, workflow_id: str, run_id: str | None = None) -> dict:
        """Get results data

        :param workflow_id: The workflow id
        :param run_id: The run id default: None

        :returns: The result
        """
        handle = await self.get_workflow_handle(workflow_id=workflow_id, run_id=run_id)

        result = await handle.result()

        return result

    async def send_signal(
        self, workflow_id: str, signal: str, run_id: str | None = None, args: dict | None = None
    ) -> None:
        """Send a signal

        :param workflow_id: The workflow id
        :param signal: The signal "name"
        :param run_id: The run id default: None
        :param args: The query args default: None

        :returns: The result
        """
        handle = await self.get_workflow_handle(workflow_id=workflow_id, run_id=run_id)

        if args is None:
            arg = _arg_unset

        else:
            arg = args

        await handle.signal(signal=signal, arg=arg)

    async def send_update(
        self, workflow_id: str, update: str, run_id: str | None = None, args: dict | None = None
    ) -> dict:
        """Send an update

        :param workflow_id: The workflow id
        :param update: The update "name"
        :param run_id: The run id default: None
        :param args: The query args default: None

        :returns: The result
        """
        handle = await self.get_workflow_handle(workflow_id=workflow_id, run_id=run_id)

        if args is None:
            arg = _arg_unset

        else:
            arg = args

        result = await handle.execute_update(update=update, arg=arg)

        return result

    async def get_workflow_data(self, status: ExecutionStatus) -> list[WorkflowExecution]:
        """Get workflow data

        :param status: The workflows status

        :returns: The result
        """
        result = []
        client = await self.get_client()

        workflows = client.list_workflows(query=f"ExecutionStatus='{status.value}'")

        async for workflow in workflows:
            result.append(workflow)

        return result
```
