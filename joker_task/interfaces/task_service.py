from abc import ABC, abstractmethod
from typing import Sequence

from joker_task.db.models import (
    Tag,
    Task,
    User,
    Workbench,
)
from joker_task.schemas import (
    TaskSchema,
    TaskUpdate,
)


class TaskServiceInterface(ABC):
    """
    Manage the creation and modification of tasks.

    Centralize task-related business rules while delegating
    specialized operations to their respective services.

    Leave transaction commits to the orchestration layer.
    """

    @abstractmethod
    async def create_task(
        self,
        user: User,
        task: TaskSchema,
        tags_db: Sequence[Tag],
        workbenches_db: Sequence[Workbench],
    ) -> Task:
        """
        Create a task belonging to the provided user.

        Associate the task with the provided tags and
        workbenches, which must belong to the same user.

        Return the created task without committing
        the transaction.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def update_task(self, task: Task, task_update: TaskUpdate) -> None:
        """
        Update the provided task using the requested changes.

        Preserve attributes that were not explicitly updated.

        Specialized changes to tags, workbenches and
        occurrences must be handled by their respective
        services.

        Do not commit the transaction.
        """
        pass  # pragma: no cover
