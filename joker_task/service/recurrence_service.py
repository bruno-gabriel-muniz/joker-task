import re
from abc import abstractmethod
from datetime import date, timedelta
from typing import Annotated, Mapping, Sequence

from fastapi import Depends

from joker_task.db.models import Task, TaskOccurrence
from joker_task.interfaces.interfaces import (
    OccurrenceServiceInterface,
    RecurrenceMode,
    RecurrenceServiceInterface,
    StrategyRecurrenceInterface,
)
from joker_task.service.occurrence_service import OccurrenceService


def _advance(reference: date, days: int) -> date | None:
    interval = timedelta(days=days)
    if date.max - reference < interval:
        return None
    return reference + interval


def _validate_quantity(quantity: int) -> None:
    if quantity <= 0:
        raise ValueError('quantity must be greater than zero')


class _RecurringStrategy(StrategyRecurrenceInterface):
    @abstractmethod
    def _next(self, reference_date: date, recurrence_code: str) -> date | None:
        pass  # pragma: no cover

    def calculate_next_occurrences(
        self,
        reference_dates: Sequence[date],
        recurrence_code: str,
        quantity: int = 1,
    ) -> Sequence[date]:
        _validate_quantity(quantity)
        dates = set()
        for reference in set(reference_dates):
            current = reference
            for _ in range(quantity):
                following = self._next(current, recurrence_code)
                if following is None:
                    break
                dates.add(following)
                current = following
        return sorted(dates)


class IntervalStrategy(_RecurringStrategy):
    def __init__(self, days: int):
        self.days = days

    def _next(self, reference_date: date, recurrence_code: str) -> date | None:
        return _advance(reference_date, self.days)


class WeekdayStrategy(_RecurringStrategy):
    week_length = 7

    def _next(self, reference_date: date, recurrence_code: str) -> date | None:
        # Sunday is index zero in the seven-day mask.
        for offset in range(1, self.week_length + 1):
            index = (reference_date.isoweekday() + offset) % self.week_length
            if recurrence_code[index] == '1':
                return _advance(reference_date, offset)
        return None


async def recurrence_events(
    task: Task,
    occurrences: OccurrenceServiceInterface,
    added: dict[date, bool],
    updated: dict[date, bool] | None = None,
) -> dict[date, date | None]:
    """Capture creations and transitions to done before applying updates."""
    events = added.copy()
    if updated and any(updated.values()):
        previous = await occurrences.get_occurrences_of_task(task)
        for occurrence in previous:
            scheduled = occurrence.occurrence_date
            if not occurrence.done and updated.get(scheduled):
                events[scheduled] = True

    today = date.today()
    return {
        scheduled: today if done else None
        for scheduled, done in events.items()
    }


class RecurrenceService(RecurrenceServiceInterface):
    strategies = {
        'daily': IntervalStrategy(1),
        'weekly': IntervalStrategy(7),
        'biweekly': IntervalStrategy(14),
        '[01]{7}': WeekdayStrategy(),
    }

    def __init__(
        self,
        occurrence_service: Annotated[
            OccurrenceServiceInterface, Depends(OccurrenceService)
        ],
    ):
        self.occurrence_service = occurrence_service

    def calculate_next_occurrences(
        self,
        task: Task,
        occurrences: Mapping[date, date | None],
        mode: RecurrenceMode,
        quantity: int = 1,
    ) -> Sequence[date]:
        _validate_quantity(quantity)
        code = task.repetition or ''
        references = [
            completed
            if mode == RecurrenceMode.COMPLETION and completed is not None
            else scheduled
            for scheduled, completed in occurrences.items()
        ]
        for pattern, strategy in self.strategies.items():
            if re.fullmatch(pattern, code):
                return strategy.calculate_next_occurrences(
                    references, code, quantity
                )
        return []

    async def update_next_occurrences(
        self,
        task: Task,
        occurrences: Mapping[date, date | None],
        mode: RecurrenceMode,
        quantity: int = 1,
    ) -> Sequence[TaskOccurrence]:
        dates = self.calculate_next_occurrences(
            task, occurrences, mode, quantity
        )
        if not dates:
            return []

        existing = await self.occurrence_service.get_occurrences_of_task(task)
        by_date = {item.occurrence_date: item for item in existing}
        missing = {day: False for day in dates if day not in by_date}
        if missing:
            created = await self.occurrence_service.create_occurrences_of_task(
                task, missing
            )
            by_date.update((item.occurrence_date, item) for item in created)
        return [by_date[day] for day in dates]
