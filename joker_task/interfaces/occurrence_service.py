from abc import ABC, abstractmethod
from datetime import date
from typing import Sequence

from joker_task.db.models import (
    Task,
    TaskOccurrence,
)


class OccurrenceServiceInterface(ABC):
    """
    Manage the persistence and validation of task occurrences.

    Each occurrence represents the execution state of
    a task on a specific date.

    Recurrence rules and next-occurrence calculations
    belong to the recurrence service.

    Leave transaction commits to the orchestration layer.
    """

    @abstractmethod
    async def validate_occurrence_changes(
        self,
        task: Task,
        occurrences_add: dict[date, bool],
        occurrences_update: dict[date, bool],
        occurrences_remove: Sequence[date],
    ) -> None:
        """
        Validate the requested occurrence changes before
        modifying their persistence state.

        Ensure that:

        - Added dates do not already exist.
        - Updated dates exist.
        - Removed dates exist.
        - Dates do not conflict across operations.
        - Removal dates are not duplicated.

        Raise the appropriate error when a requested
        operation is invalid.

        Do not modify occurrences.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def create_occurrences_of_task(
        self,
        task: Task,
        occurrences: dict[date, bool],
    ) -> Sequence[TaskOccurrence]:
        """
        Create occurrences associated with the provided task.

        Each dictionary entry represents an occurrence date
        and its completion state.

        Return the created occurrence objects.

        Do not generate additional recurring occurrences
        or commit the transaction.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def get_occurrences_of_task(
        self, task: Task
    ) -> Sequence[TaskOccurrence]:
        """
        Retrieve all occurrences associated with the task.

        Return an empty collection when the task has
        no registered occurrences.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def update_occurrences_of_task(
        self,
        task: Task,
        occurrences: dict[date, bool],
    ) -> None:
        """
        Update the completion state of existing occurrences.

        Use each date to identify the corresponding
        occurrence and update its completion state.

        Requested changes must be validated before execution.

        Do not calculate recurring dates or commit
        the transaction.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def remove_occurrences_of_task(
        self,
        task: Task,
        occurrences: Sequence[date],
    ) -> None:
        """
        Remove occurrences matching the provided dates.

        Restrict removal to occurrences belonging to
        the provided task.

        Requested changes must be validated before execution.

        Do not delete the task or commit the transaction.
        """
        pass  # pragma: no cover
