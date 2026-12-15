from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from freezegun import freeze_time

from joker_task.interfaces.recurrence import RecurrenceMode
from joker_task.service.recurrence_service import (
    IntervalStrategy,
    RecurrenceService,
    WeekdayStrategy,
)


@pytest.mark.parametrize(
    ('code', 'expected'),
    [
        ('daily', date(2026, 1, 6)),
        ('weekly', date(2026, 1, 12)),
        ('0111110', date(2026, 1, 6)),
        ('1000001', date(2026, 1, 10)),
        ('1000000', date(2026, 1, 11)),
        ('0100000', date(2026, 1, 12)),
        ('0000000', None),
        ('unknown', None),
        (None, None),
    ],
)
def test_next_date(code, expected):
    service = RecurrenceService(AsyncMock())
    task = SimpleNamespace(repetition=code)
    monday = date(2026, 1, 5)
    dates = [expected] if expected else []
    assert (
        service.calculate_next_occurrences(
            task, {monday: date(2026, 1, 8)}, RecurrenceMode.SCHEDULED
        )
        == dates
    )
    assert (
        service.calculate_next_occurrences(
            task, {monday: None}, RecurrenceMode.COMPLETION
        )
        == dates
    )


@pytest.mark.parametrize('quantity', [0, -1])
def test_invalid_quantity(quantity):
    for strategy in (IntervalStrategy(1), WeekdayStrategy()):
        with pytest.raises(ValueError, match='quantity'):
            strategy.calculate_next_occurrences([], '1111111', quantity)
    with pytest.raises(ValueError, match='quantity'):
        RecurrenceService(AsyncMock()).calculate_next_occurrences(
            SimpleNamespace(repetition=None),
            {},
            RecurrenceMode.SCHEDULED,
            quantity,
        )


def test_reference_dates_by_mode():
    service = RecurrenceService(AsyncMock())
    task = SimpleNamespace(repetition='biweekly')
    completed = date(2026, 12, 15)
    sources = {completed: completed, date(2026, 12, 14): completed}
    assert service.calculate_next_occurrences(
        task, sources, RecurrenceMode.SCHEDULED
    ) == [date(2026, 12, 28), date(2026, 12, 29)]
    assert service.calculate_next_occurrences(
        task, sources, RecurrenceMode.COMPLETION
    ) == [date(2026, 12, 29)]


def test_weekday_quantity_per_reference():
    strategy = WeekdayStrategy()
    friday = date(2026, 1, 9)
    monday = date(2026, 1, 12)
    assert strategy.calculate_next_occurrences(
        [monday, friday], '0111110', 2
    ) == [monday, date(2026, 1, 13), date(2026, 1, 14)]


@pytest.mark.asyncio
@pytest.mark.parametrize('sources', [{}, {date.max: None}])
async def test_no_dates_do_not_write(sources):
    occurrences = AsyncMock()
    service = RecurrenceService(occurrences)
    assert (
        await service.update_next_occurrences(
            SimpleNamespace(repetition='daily'),
            sources,
            RecurrenceMode.SCHEDULED,
        )
        == []
    )
    assert not occurrences.mock_calls


@pytest.mark.asyncio
async def test_batch_reuses_existing_without_compensation():
    occurrences = AsyncMock()
    service = RecurrenceService(occurrences)
    task = SimpleNamespace(repetition='daily')
    first, second, third, fourth = [date(2026, 1, day) for day in range(1, 5)]
    existing = SimpleNamespace(occurrence_date=third, done=True)
    created = [
        SimpleNamespace(occurrence_date=d, done=False)
        for d in (fourth, second)
    ]
    occurrences.get_occurrences_of_task.return_value = [existing]
    occurrences.create_occurrences_of_task.return_value = created
    result = await service.update_next_occurrences(
        task, {second: None, first: None}, RecurrenceMode.SCHEDULED, 2
    )
    assert result == [created[1], existing, created[0]]
    assert result[1] is existing
    assert existing.done is True
    occurrences.get_occurrences_of_task.assert_awaited_once_with(task)
    occurrences.create_occurrences_of_task.assert_awaited_once_with(
        task, {second: False, fourth: False}
    )


def test_scheduled_recurrence(auth_client_alice):
    client = auth_client_alice
    monday, tuesday, wednesday = '2026-01-05', '2026-01-06', '2026-01-07'
    data = client.post(
        '/tasks/',
        json={
            'title': 'Daily',
            'repetition': '1111111',
            'occurrences': {monday: False, tuesday: True},
        },
    ).json()
    assert data['recurrence_mode'] == 'scheduled'
    assert data['occurrences'] == {
        monday: False,
        tuesday: True,
        wednesday: False,
    }
    url = f'/tasks/{data["id_task"]}'
    updated = client.patch(url, json={'occurrences_update': {monday: True}})
    assert updated.json()['occurrences'] == {
        monday: True,
        tuesday: True,
        wednesday: False,
    }


def test_completion_recurrence(auth_client_alice):
    client = auth_client_alice
    monday, tuesday, friday = '2026-01-05', '2026-01-06', '2026-01-09'
    data = client.post(
        '/tasks/',
        json={
            'title': 'Daily',
            'repetition': 'daily',
            'recurrence_mode': 'completion',
        },
    ).json()
    url = f'/tasks/{data["id_task"]}'
    added = client.patch(url, json={'occurrences_add': {monday: False}})
    assert added.json()['occurrences'] == {monday: False, tuesday: False}
    patch = {'occurrences_update': {monday: True}}
    with freeze_time('2026-01-08', real_asyncio=True):
        completed = client.patch(url, json=patch)
    expected = {monday: True, tuesday: False, friday: False}
    assert completed.json()['occurrences'] == expected
    repeated = client.patch(url, json=patch)
    assert repeated.json()['occurrences'] == expected
    result = client.patch(
        url,
        json={
            'recurrence_mode': 'scheduled',
            'occurrences_update': {friday: True},
        },
    )
    assert result.json()['occurrences']['2026-01-10'] is False
    assert client.get(url).json()['recurrence_mode'] == 'scheduled'


def test_batch_completion_merges_dates(auth_client_alice):
    client = auth_client_alice
    first, second = '2026-01-14', '2026-01-15'
    data = client.post(
        '/tasks/',
        json={
            'title': 'Fortnightly',
            'repetition': 'biweekly',
            'recurrence_mode': 'completion',
        },
    ).json()
    with freeze_time('2026-01-15', real_asyncio=True):
        result = client.patch(
            f'/tasks/{data["id_task"]}',
            json={'occurrences_add': {first: True, second: True}},
        )
    assert result.json()['occurrences'] == {
        first: True,
        second: True,
        '2026-01-29': False,
    }
