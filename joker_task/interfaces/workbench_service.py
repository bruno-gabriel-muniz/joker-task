from abc import ABC, abstractmethod
from typing import Sequence

from joker_task.db.models import (
    Task,
    User,
    Workbench,
)
from joker_task.schemas import (
    WorkbenchSchema,
)


class WorkbenchServiceInterface(ABC):
    """
    Manage workbenches and their associations with tasks.

    Workbenches provide reusable organizational spaces
    without imposing a specific productivity methodology.

    Ensure that operations respect user ownership.
    """

    @abstractmethod
    async def create_workbench(
        self, workbench: WorkbenchSchema, user: User
    ) -> Workbench:
        """
        Create a workbench belonging to the provided user.

        Validate name availability and initialize its columns.

        Return the created workbench without committing
        the transaction.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def collect_workbench_by_id(
        self, user: User, id_workbench: int
    ) -> Workbench:
        """
        Retrieve a workbench by its identifier.

        Ensure that the workbench belongs to the user.

        Raise a not-found error if the workbench does not
        exist or does not belong to the user.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def collect_workbenches_by_id(
        self, user: User, id_workbenches: Sequence[int]
    ) -> Sequence[Workbench]:
        """
        Retrieve workbenches matching the provided identifiers.

        Ensure that all requested workbenches exist and
        belong to the provided user.

        Raise a not-found error if any requested workbench
        is unavailable to the user.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def collect_workbenches(self, user: User) -> Sequence[Workbench]:
        """
        Retrieve all workbenches belonging to the user.

        Return an empty collection when no workbenches exist.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def check_workbench_name_exists(self, user: User, name: str) -> None:
        """
        Check whether a workbench name is already in use
        by the provided user.

        Raise a conflict error when the name is unavailable.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def update_workbenches_of_task(
        self,
        user: User,
        task: Task,
        workbenches_add: Sequence[int] | None,
        workbenches_remove: Sequence[int] | None,
    ) -> None:
        """
        Update the associations between a task and workbenches.

        Add or remove associations using the provided
        workbench identifiers.

        Preserve associations that were not affected
        by the requested changes.

        Removing an association must not delete the workbench.

        Do not commit the transaction.
        """
        pass  # pragma: no cover
