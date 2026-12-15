from datetime import date, datetime
from typing import List, Sequence

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, registry, relationship

table_registry = registry()


@table_registry.mapped_as_dataclass
class User:
    __tablename__ = 'users'

    email: Mapped[str] = mapped_column(String, primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True)
    password: Mapped[str] = mapped_column(String, nullable=False)

    tasks: Mapped[List['Task']] = relationship(
        back_populates='user', init=False
    )
    tags: Mapped[List['Tag']] = relationship(back_populates='user', init=False)

    workbenches: Mapped[List['Workbench']] = relationship(
        back_populates='user', init=False
    )
    views: Mapped[List['View']] = relationship(
        back_populates='user', init=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        init=False,
        server_default=func.now(),
        server_onupdate=func.now(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, init=False, server_default=func.now()
    )


task_tag = Table(
    'task_tag',
    table_registry.metadata,
    Column('id_task', ForeignKey('tasks.id_task'), primary_key=True),
    Column('id_tag', ForeignKey('tags.id_tag'), primary_key=True),
)


task_workbench = Table(
    'task_workbench',
    table_registry.metadata,
    Column('id_task', ForeignKey('tasks.id_task'), primary_key=True),
    Column(
        'id_workbench',
        ForeignKey('workbenches.id_workbench'),
        primary_key=True,
    ),
)


@table_registry.mapped_as_dataclass
class Task:
    __tablename__ = 'tasks'

    id_task: Mapped[int] = mapped_column(
        Integer, primary_key=True, init=False, autoincrement=True
    )
    user_email: Mapped[str] = mapped_column(ForeignKey('users.email'))
    user: Mapped['User'] = relationship(back_populates='tasks')

    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)

    done: Mapped[bool] = mapped_column(Boolean, nullable=True)
    reminder: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    repetition: Mapped[str | None] = mapped_column(String, nullable=True)
    state: Mapped[str | None] = mapped_column(String, nullable=True)  # Kanban

    tags: Mapped[List['Tag']] = relationship(
        'Tag',
        secondary=task_tag,
        back_populates='tasks',
        lazy='selectin',
    )
    workbenches: Mapped[List['Workbench']] = relationship(
        'Workbench',
        secondary=task_workbench,
        back_populates='tasks',
        lazy='selectin',
    )
    occurrences: Mapped[List['TaskOccurrence']] = relationship(
        back_populates='task', init=False, cascade='all, delete-orphan'
    )
    priority: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    recurrence_mode: Mapped[str] = mapped_column(
        String, default='scheduled', server_default='scheduled'
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        init=False,
        server_default=func.now(),
        server_onupdate=func.now(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, init=False, server_default=func.now()
    )


@table_registry.mapped_as_dataclass
class TaskOccurrence:
    __tablename__ = 'task_occurrences'
    __table_args__ = (UniqueConstraint('id_task', 'occurrence_date'),)

    id_task_occurrence: Mapped[int] = mapped_column(
        Integer, primary_key=True, init=False, autoincrement=True
    )

    id_task: Mapped[int] = mapped_column(
        ForeignKey('tasks.id_task', ondelete='CASCADE')
    )
    task: Mapped['Task'] = relationship(back_populates='occurrences')
    occurrence_date: Mapped[date] = mapped_column(Date, nullable=False)
    done: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        init=False,
        server_default=func.now(),
        server_onupdate=func.now(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, init=False, server_default=func.now()
    )


@table_registry.mapped_as_dataclass
class Tag:
    __tablename__ = 'tags'
    __table_args__ = (UniqueConstraint('user_email', 'name'),)

    id_tag: Mapped[int] = mapped_column(
        Integer, primary_key=True, init=False, autoincrement=True
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    color_hex: Mapped[str | None] = mapped_column(String, nullable=True)

    user_email: Mapped[str] = mapped_column(ForeignKey('users.email'))
    user: Mapped['User'] = relationship(back_populates='tags')

    tasks: Mapped[List['Task']] = relationship(
        'Task',
        secondary=task_tag,
        back_populates='tags',
        lazy='selectin',
        init=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        init=False,
        server_default=func.now(),
        server_onupdate=func.now(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, init=False, server_default=func.now()
    )


@table_registry.mapped_as_dataclass
class Workbench:
    __tablename__ = 'workbenches'
    __table_args__ = (UniqueConstraint('user_email', 'name'),)

    user_email: Mapped[str] = mapped_column(ForeignKey('users.email'))
    user: Mapped['User'] = relationship(back_populates='workbenches')

    tasks: Mapped[List['Task']] = relationship(
        'Task',
        secondary=task_workbench,
        back_populates='workbenches',
        lazy='selectin',
        init=False,
    )

    name: Mapped[str] = mapped_column(String, nullable=False)
    columns: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    id_workbench: Mapped[int] = mapped_column(
        Integer, primary_key=True, init=False, autoincrement=True
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        init=False,
        server_default=func.now(),
        server_onupdate=func.now(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, init=False, server_default=func.now()
    )


@table_registry.mapped_as_dataclass
class View:
    __tablename__ = 'views'
    __table_args__ = (UniqueConstraint('user_email', 'name'),)

    user_email: Mapped[str] = mapped_column(ForeignKey('users.email'))
    user: Mapped['User'] = relationship(back_populates='views')

    name: Mapped[str] = mapped_column(String, nullable=False)
    filters: Mapped[List['Filter']] = relationship(
        back_populates='view',
        init=False,
        cascade='all, delete-orphan',
    )
    id_view: Mapped[int] = mapped_column(
        Integer, primary_key=True, init=False, autoincrement=True
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        init=False,
        server_default=func.now(),
        server_onupdate=func.now(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, init=False, server_default=func.now()
    )


@table_registry.mapped_as_dataclass
class Filter:
    __tablename__ = 'filters'

    id_view: Mapped[int] = mapped_column(ForeignKey('views.id_view'))
    view: Mapped['View'] = relationship(back_populates='filters')

    id_filter: Mapped[int] = mapped_column(
        Integer, primary_key=True, init=False, autoincrement=True
    )
    title: Mapped[str | None] = mapped_column(
        String, nullable=True, default=None
    )
    description: Mapped[str | None] = mapped_column(
        String, nullable=True, default=None
    )
    done: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True, default=None
    )
    tags: Mapped[Sequence[str] | None] = mapped_column(
        JSON, nullable=True, default=None
    )
    reminder: Mapped[Sequence[str | None] | None] = mapped_column(
        JSON, nullable=True, default=None
    )
    repetition: Mapped[str | None] = mapped_column(
        String, nullable=True, default=None
    )
    state: Mapped[Sequence[str] | None] = mapped_column(
        JSON, nullable=True, default=None
    )
    priority: Mapped[tuple[int | None, int | None]] = mapped_column(
        JSON, nullable=True, default=None
    )

    offset: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    limit: Mapped[int] = mapped_column(Integer, default=100, nullable=False)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        init=False,
        server_default=func.now(),
        server_onupdate=func.now(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, init=False, server_default=func.now()
    )
