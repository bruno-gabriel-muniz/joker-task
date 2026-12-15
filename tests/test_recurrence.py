from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from freezegun import freeze_time

from joker_task.interfaces.recurrence import RecurrenceMode
from joker_task.service.recurrence_service import RecurrenceService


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
    assert (
        service.calculate_next_occurrence(
            task, monday, date(2026, 1, 8), RecurrenceMode.SCHEDULED
        )
        == expected
    )
    assert (
        service.calculate_next_occurrence(
            task, monday, None, RecurrenceMode.COMPLETION
        )
        == expected
    )


@pytest.mark.asyncio
async def test_last_date_does_not_write():
    occurrences = AsyncMock()
    service = RecurrenceService(occurrences)
    assert (
        await service.update_next_occurrence(
            SimpleNamespace(repetition='daily'),
            date.max,
            None,
            RecurrenceMode.SCHEDULED,
        )
        is None
    )
    assert not occurrences.mock_calls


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
