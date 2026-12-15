from abc import ABC, abstractmethod
from datetime import date
from enum import StrEnum

from joker_task.db.models import (
    Task,
    TaskOccurrence,
)


class RecurrenceMode(StrEnum):
    """
    Define the reference date used to calculate recurrence.

    The user must be able to select the recurrence mode
    independently for each recurring task.

    SCHEDULED:
        Preserve the original recurrence schedule by using
        the scheduled occurrence date.

    COMPLETION:
        Restart the recurrence interval by using
        the actual completion date.

    Example:
        A daily occurrence scheduled for Monday and
        completed on Thursday generates:

        SCHEDULED -> Tuesday.
        COMPLETION -> Friday.
    """

    SCHEDULED = 'scheduled'
    COMPLETION = 'completion'


class StrategyRecurrenceInterface(ABC):
    """
    Define a strategy for calculating recurring dates.

    Each strategy implements a specific recurrence rule
    independently of persistence and recurrence mode.

    Strategies must be deterministic and must not access
    or modify the database.
    """

    @abstractmethod
    def calculate_next_occurrence(
        self,
        reference_date: date,
        recurrence_code: str,
    ) -> date | None:
        """
        Calculate the next occurrence from a reference date
        according to the recurrence rule.

        The resulting date must be later than the
        provided reference date.

        Strategies must not access or modify the database.

        Return None when no further occurrence is expected.
        """
        pass  # pragma: no cover


class RecurrenceServiceInterface(ABC):
    """
    Coordinate the generation of recurring task occurrences.

    Interpret recurrence codes and select the appropriate
    strategy through a strategy dictionary.

    Support user-defined recurrence modes independently
    of recurrence frequency.

    Delegate occurrence persistence to the occurrence service.

    Recurrence generation is triggered by the creation
    or completion of an occurrence, without requiring
    a background scheduler.
    """

    @abstractmethod
    def calculate_next_occurrence(
        self,
        task: Task,
        occurrence_date: date,
        completion_date: date | None,
        mode: RecurrenceMode,
    ) -> date | None:
        """
        Select the appropriate recurrence strategy and
        calculate the next occurrence.

        The user must be able to choose between two modes:

        SCHEDULED:
            Calculate from the scheduled occurrence date,
            preserving the original recurrence schedule.

        COMPLETION:
            Calculate from the actual completion date,
            restarting the recurrence interval.

        Example:
            A daily occurrence scheduled for Monday and
            completed on Thursday generates:

            SCHEDULED -> Tuesday.
            COMPLETION -> Friday.

        When no completion date is available, use the
        scheduled occurrence date as the reference.

        Return None if the task has no recurrence or
        no further occurrence is expected.

        Do not modify the database.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def update_next_occurrence(
        self,
        task: Task,
        occurrence_date: date,
        completion_date: date | None,
        mode: RecurrenceMode,
    ) -> TaskOccurrence | None:
        """
        Ensure the next occurrence exists when an occurrence
        is created or completed.

        Select the recurrence strategy and calculate
        the next occurrence using the selected mode.

        Delegate persistence to OccurrenceServiceInterface.

        New occurrences must be initialized as incomplete.

        If the calculated occurrence already exists,
        preserve its completion state and return it.

        Return None when no further occurrence is expected.

        Do not create duplicate occurrences, trigger recursive
        generation or commit the transaction.
        """
        pass  # pragma: no cover
