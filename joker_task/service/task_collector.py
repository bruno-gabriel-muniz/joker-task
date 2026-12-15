from http import HTTPStatus
from typing import Annotated

from fastapi import Depends, HTTPException
from loguru import logger
from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from joker_task.db.database import get_session
from joker_task.db.models import Task, User
from joker_task.interfaces.interfaces import TaskCollectorInterface
from joker_task.schemas import FilterSchema
from joker_task.service.make_filters import factory_make_filter

T_Session = Annotated[AsyncSession, Depends(get_session)]


class TaskCollector(TaskCollectorInterface):
    def __init__(self, session: T_Session):
        logger.info('starting collector')
        self.session = session

    async def collect_task_by_id(self, user: User, id_task: int) -> Task:
        logger.info(f'collecting task with id = {id_task}')
        task = await self.session.scalar(
            select(Task).where(
                Task.user_email == user.email, Task.id_task == id_task
            )
        )
        if not task:
            raise HTTPException(HTTPStatus.NOT_FOUND, 'task not found')
        return task

    async def collect_task_by_filter(
        self, user: User, filter: FilterSchema
    ) -> list[Task]:
        logger.info('collecting tasks with filters')
        filter_sql = (
            select(Task)
            .options(selectinload(Task.occurrences))
            .where(Task.user_email == user.email)
        )

        for campo in type(filter).model_fields:
            filter_sql = self._make_filter(campo, filter, filter_sql)

        logger.debug('searching tasks')
        result: list[Task] = list(
            (
                await self.session.scalars(filter_sql.order_by(Task.id_task))
            ).all()
        )

        return result

    @staticmethod
    def _make_filter(
        campo: str, filter: FilterSchema, filter_sql: Select
    ) -> Select:
        field_info = filter.__class__.model_fields.get(campo)

        if not getattr(filter, campo) or not (
            field_info and field_info.json_schema_extra
        ):
            logger.debug('returning filter_sql unchanged')
            return filter_sql

        logger.info(f'updating filter with {campo}')
        make_filter = factory_make_filter(
            field_info.json_schema_extra.get('search_logic')
        )
        return make_filter.make(filter_sql, getattr(filter, campo), campo)
