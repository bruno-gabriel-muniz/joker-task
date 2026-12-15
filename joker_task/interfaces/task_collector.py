from abc import ABC, abstractmethod

from joker_task.db.models import (
    Task,
    User,
)
from joker_task.schemas import (
    FilterSchema,
)


class TaskCollectorInterface(ABC):
    """
    Collect tasks belonging to a specific user.

    Centralize task retrieval and dynamic filtering without
    modifying the collected tasks.
    """

    @abstractmethod
    async def collect_task_by_id(self, user: User, id_task: int) -> Task:
        """
        Retrieve a task by its identifier.

        Ensure that the task belongs to the provided user.

        Raise a not-found error if the task does not exist
        or does not belong to the user.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def collect_task_by_filter(
        self, user: User, filter: FilterSchema
    ) -> list[Task]:
        """
        Retrieve tasks matching the provided filter.

        Restrict results to tasks belonging to the user.
        Apply the requested filtering and pagination rules.

        Return an empty list when no tasks match.
        """
        pass  # pragma: no cover
