# Example Activities

```python
"""
Git activities
"""

from typing import Sequence, Any
import tempfile
from pathlib import Path
import temporalio.workflow
from temporalio.exceptions import ApplicationError
from temporalio import activity

with temporalio.workflow.unsafe.imports_passed_through():
    from temporal_private.integrations.git import GitClient, github_get_file
    from temporal_private.integrations.hvac import HvacClient
    from temporal_private.temporal.schemas.gitschemas.activities import (
        InputCloneGITRepositoryActivity,
        OutputCloneGITRepositoryActivity,
        InputGetFileFromGITRepositoryActivity,
        OutputGetFileFromGITRepositoryActivity,
    )


class GitHubActivities:
    """GitHub Activities"""

    @property
    async def github_secrets(self) -> dict | None:
        """The github secrets

        :return: The github secrets
        """
        activity.logger.info("retrieving github credentials")
        return await HvacClient().get_github_secrets()

    async def get_git_client(self, repository: str, clone_path: str) -> GitClient:
        """Get the Git client

        :param repository: The repository
        :param clone_path: The path to clone to

        :return: The Git client
        """
        secrets = await self.github_secrets

        activity.logger.info("retrieving github client")
        return GitClient(
            username="__token__",
            password=secrets["token"],
            repository=repository,
            clone_path=clone_path,
        )

    @activity.defn(name="clone-git-repository-activity")
    async def clone_git_repository_activity(
        self,
        input_data: InputCloneGITRepositoryActivity,
    ) -> dict:
        """This activity clones a git repository

        :param input_data: input data

        :return: The cloned path information
        """
        try:
            activity_id = activity.info().activity_id
            workflow_run_id = activity.info().workflow_run_id

            clone_path = Path(tempfile.gettempdir()) / f"{workflow_run_id}-{activity_id}"

            git_client = await self.get_git_client(repository=input_data.repository, clone_path=clone_path.as_posix())

            activity.logger.info("cloning repository")
            await git_client.clone(branch_or_tag=input_data.branch_or_tag)

        except Exception as e:
            raise ApplicationError(
                message=f"{e}",
                non_retryable=False,
            ) from e

        return OutputCloneGITRepositoryActivity(
            repository=input_data.repository, branch_or_tag=input_data.branch_or_tag, cloned_path=clone_path.as_posix()
        ).model_dump()

    @activity.defn(name="get-file-from-git-repository-activity")
    async def get_file_from_git_repository_activity(
        self,
        input_data: InputGetFileFromGITRepositoryActivity,
    ) -> OutputGetFileFromGITRepositoryActivity:
        """This activity gets a file from a git repository

        :param input_data: input data

        :return: The file
        """
        try:
            secrets = await self.github_secrets
            activity.logger.info("getting git file repository")
            file = await github_get_file(
                token=secrets["token"], repository=input_data.repository, branch=input_data.branch, path=input_data.path
            )

        except Exception as e:
            raise ApplicationError(
                message=f"{e}",
                non_retryable=False,
            ) from e

        return OutputGetFileFromGITRepositoryActivity(
            repository=input_data.repository, branch=input_data.branch, path=input_data.path, file=file
        )


# IMPORTANT: To use activities as a class you MUST instantiate the class FIRST
github_activities = GitHubActivities()

GIT_ACTIVITIES: Sequence[Any] = [
    github_activities.clone_git_repository_activity,
    github_activities.get_file_from_git_repository_activity,
]
```
