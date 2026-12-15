from abc import ABC, abstractmethod
from datetime import date
from enum import StrEnum
from typing import Mapping, Sequence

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

        SCHEDULED -> Tuesday, Wednesday, Thursday...
        COMPLETION -> Friday, Saturday, Sunday...
    """

    SCHEDULED = 'scheduled'
    COMPLETION = 'completion'


class StrategyRecurrenceInterface(ABC):
    """
    Define a strategy for calculating recurring dates.

    Each strategy implements a specific recurrence rule
    independently of persistence and recurrence mode.

    Strategies must support multiple reference dates
    in a single operation.

    Strategies must be deterministic and must not access
    or modify the database.
    """

    @abstractmethod
    def calculate_next_occurrences(
        self,
        reference_dates: Sequence[date],
        recurrence_code: str,
        quantity: int = 1,
    ) -> Sequence[date]:
        """
        Calculate up to the requested number of occurrences
        for each provided reference date.

        Apply the recurrence rule independently to each
        reference date.

        The quantity represents the maximum number of
        occurrences generated per reference date,
        not the total number of returned dates.

        Each calculated date must:

        - Be later than its corresponding reference date.
        - Respect the recurrence rule.

        Merge the calculated dates into a single sequence,
        removing duplicates and sorting chronologically.

        The quantity must be greater than zero.
        Raise ValueError otherwise.

        Return an empty sequence when no reference dates
        are provided or no further occurrences are expected.

        Do not access or modify the database.
        """
        pass  # pragma: no cover


class RecurrenceServiceInterface(ABC):
    """
    Coordinate the generation of recurring task occurrences.

    Interpret recurrence codes and select the appropriate
    strategy through a strategy dictionary.

    Support user-defined recurrence modes independently
    of recurrence frequency.

    Process multiple source occurrences in a single
    operation, without requiring the caller to iterate
    over them individually.

    Delegate occurrence persistence to the occurrence service.

    Recurrence generation is triggered by the creation
    or completion of occurrences, without requiring
    a background scheduler.
    """

    @abstractmethod
    def calculate_next_occurrences(
        self,
        task: Task,
        occurrences: Mapping[date, date | None],
        mode: RecurrenceMode,
        quantity: int = 1,
    ) -> Sequence[date]:
        """
        Select the appropriate recurrence strategy and
        calculate recurring dates for multiple occurrences.

        Each mapping entry represents:

        - Key: the scheduled occurrence date.
        - Value: the actual completion date, or None
          when the occurrence is incomplete.

        The user must be able to choose between two modes:

        SCHEDULED:
            Use each scheduled occurrence date as its
            reference date.

        COMPLETION:
            Use each actual completion date as its
            reference date.

        When no completion date is available, use the
        corresponding scheduled occurrence date.

        The quantity represents the maximum number of
        occurrences calculated per source occurrence.

        Example:
            Consider a task recurring every 14 days,
            with occurrences scheduled for December 14
            and December 15, both completed on December 15.

            With quantity equal to one:

            SCHEDULED:
                December 28 and December 29.

            COMPLETION:
                December 29.

            Identical calculated dates are merged into
            a single occurrence.

        The quantity must be greater than zero.
        Raise ValueError otherwise.

        Return unique dates in chronological order.

        Return an empty sequence if the task has no
        recurrence, no source occurrences are provided,
        or no further occurrences are expected.

        Do not modify the database.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def update_next_occurrences(
        self,
        task: Task,
        occurrences: Mapping[date, date | None],
        mode: RecurrenceMode,
        quantity: int = 1,
    ) -> Sequence[TaskOccurrence]:
        """
        Ensure that recurring occurrences exist for all
        provided source occurrences.

        Process all source occurrences in a single
        service operation.

        Calculate the upcoming dates according to the
        selected recurrence mode and strategy.

        The quantity represents the maximum number of
        occurrences generated per source occurrence.

        Merge duplicate calculated dates before persistence.

        Delegate persistence to OccurrenceServiceInterface.

        Prefer batch retrieval and creation of occurrences
        instead of individual persistence operations.

        New occurrences must be initialized as incomplete.

        If a calculated occurrence already exists,
        preserve its completion state and reuse it.

        Return both newly created and existing occurrences
        corresponding to the calculated dates.

        Return occurrences in chronological order,
        without duplicates.

        Return an empty sequence when no further
        occurrences are expected.

        Do not create additional dates to compensate
        for occurrences that already exist or overlap.

        Do not create duplicate occurrences, trigger
        recursive generation or commit the transaction.
        """
        pass  # pragma: no cover
