import re
from datetime import date, timedelta
from typing import Annotated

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


class IntervalStrategy(StrategyRecurrenceInterface):
    def __init__(self, days: int):
        self.days = days

    def calculate_next_occurrence(
        self, reference_date: date, recurrence_code: str
    ) -> date | None:
        return _advance(reference_date, self.days)


class WeekdayStrategy(StrategyRecurrenceInterface):
    week_length = 7

    def calculate_next_occurrence(
        self, reference_date: date, recurrence_code: str
    ) -> date | None:
        # Sunday is index zero in the seven-day mask.
        for offset in range(1, self.week_length + 1):
            index = (reference_date.isoweekday() + offset) % self.week_length
            if recurrence_code[index] == '1':
                return _advance(reference_date, offset)
        return None


class RecurrenceService(RecurrenceServiceInterface):
    strategies = {
        'daily': IntervalStrategy(1),
        'weekly': IntervalStrategy(7),
        '[01]{7}': WeekdayStrategy(),
    }

    def __init__(
        self,
        occurrence_service: Annotated[
            OccurrenceServiceInterface, Depends(OccurrenceService)
        ],
    ):
        self.occurrence_service = occurrence_service

    def calculate_next_occurrence(
        self,
        task: Task,
        occurrence_date: date,
        completion_date: date | None,
        mode: RecurrenceMode,
    ) -> date | None:
        code = task.repetition or ''
        reference = occurrence_date
        if mode == RecurrenceMode.COMPLETION and completion_date is not None:
            reference = completion_date
        for pattern, strategy in self.strategies.items():
            if re.fullmatch(pattern, code):
                return strategy.calculate_next_occurrence(reference, code)
        return None

    async def update_next_occurrence(
        self,
        task: Task,
        occurrence_date: date,
        completion_date: date | None,
        mode: RecurrenceMode,
    ) -> TaskOccurrence | None:
        next_date = self.calculate_next_occurrence(
            task, occurrence_date, completion_date, mode
        )
        if next_date is None:
            return None

        existing = await self.occurrence_service.get_occurrences_of_task(task)
        for occurrence in existing:
            if occurrence.occurrence_date == next_date:
                return occurrence

        created = await self.occurrence_service.create_occurrences_of_task(
            task, {next_date: False}
        )
        return created[0]
