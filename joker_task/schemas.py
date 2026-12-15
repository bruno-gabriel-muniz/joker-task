from datetime import date, datetime
from typing import Sequence

from pydantic import BaseModel, EmailStr, Field

from joker_task.interfaces.recurrence import RecurrenceMode

LOGIC_LIKE = 'LIKE'
LOGIC_WITH_TAGS = 'WITH_TAGS'
LOGIC_IN_LIST = 'IN_LIST'
LOGIC_EXACT = 'EXACT'
LOGIC_RANGE = 'RANGE'


class Message(BaseModel):
    message: str


class UserUpdate(BaseModel):
    username: str
    password: str


class UserPublic(BaseModel):
    email: EmailStr
    username: str


class UserSchema(UserPublic):
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'


class TagSchema(BaseModel):
    name: str
    color_hex: str | None = None


class TagUpdate(BaseModel):
    name: str | None = None
    color_hex: str | None = None


class TagPublic(BaseModel):
    name: str
    color_hex: str | None = None
    id_tag: int
    user_email: EmailStr
    created_at: datetime
    updated_at: datetime


class WorkbenchUpdate(BaseModel):
    name: str | None = None
    columns_add: list[str] | None = None
    columns_remove: list[str] | None = None


class WorkbenchSchema(BaseModel):
    name: str
    columns: list[str] = Field(default_factory=list)


class WorkbenchPublic(WorkbenchSchema):
    id_workbench: int
    user_email: EmailStr
    created_at: datetime
    updated_at: datetime


class WorkbenchWithTasks(BaseModel):
    workbench: WorkbenchPublic
    # columns: list[dict[str, 'TaskPublic']] # TODO
    tasks: list['TaskPublic']


class TaskSchema(BaseModel):
    title: str
    description: str | None = None
    done: bool | None = None
    tags: Sequence[TagSchema] = Field(default_factory=list)
    workbenches: Sequence[int] = Field(default_factory=list)
    reminder: datetime | None = None
    repetition: str | None = None
    recurrence_mode: RecurrenceMode = RecurrenceMode.SCHEDULED
    occurrences: dict[date, bool] = Field(default_factory=dict)
    state: str | None = None
    priority: int = 100


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    done: bool | None = None
    tags_add: Sequence[TagSchema] | None = None
    tags_remove: Sequence[TagSchema] | None = None
    workbenches_add: Sequence[int] | None = None
    workbenches_remove: Sequence[int] | None = None
    reminder: datetime | None = None
    repetition: str | None = None
    recurrence_mode: RecurrenceMode | None = None
    occurrences_update: dict[date, bool] = Field(default_factory=dict)
    occurrences_add: dict[date, bool] = Field(default_factory=dict)
    occurrences_remove: Sequence[date] = Field(default_factory=list)
    state: str | None = None
    priority: int = 100


class TaskPublic(TaskSchema):
    id_task: int
    tags: Sequence[TagPublic] = Field(default_factory=list)
    user_email: EmailStr
    created_at: datetime
    updated_at: datetime


class FilterPage(BaseModel):
    offset: int = Field(0, ge=0)
    limit: int = Field(100, ge=1)


class FilterSchema(FilterPage):
    title: str | None = Field(
        default=None, json_schema_extra={'search_logic': LOGIC_LIKE}
    )
    description: str | None = Field(
        default=None, json_schema_extra={'search_logic': LOGIC_LIKE}
    )
    done: bool | None = Field(
        default=None, json_schema_extra={'search_logic': LOGIC_EXACT}
    )
    tags: Sequence[str] | None = Field(
        default=None, json_schema_extra={'search_logic': LOGIC_WITH_TAGS}
    )
    reminder: tuple[datetime | None, datetime | None] | None = Field(
        default=None, json_schema_extra={'search_logic': LOGIC_RANGE}
    )
    repetition: str | None = Field(
        default=None, json_schema_extra={'search_logic': LOGIC_EXACT}
    )
    state: Sequence[str] | None = Field(
        default=None, json_schema_extra={'search_logic': LOGIC_IN_LIST}
    )
    priority: tuple[int | None, int | None] | None = Field(
        default=None, json_schema_extra={'search_logic': LOGIC_RANGE}
    )


class FilterPublic(FilterSchema):
    id_filter: int
    created_at: datetime
    updated_at: datetime


class ViewSchema(BaseModel):
    name: str
    filters: list[FilterPublic | FilterSchema] = Field(default_factory=list)


class ViewPublic(ViewSchema):
    id_view: int
    user_email: EmailStr
    created_at: datetime
    updated_at: datetime


class ViewSoft(BaseModel):
    name: str
    id_view: int
    user_email: EmailStr
    created_at: datetime
    updated_at: datetime


class ViewResult(BaseModel):
    result: dict[int, list[TaskPublic]]


class ViewUpdate(BaseModel):
    name: str


class ResponseTasks(BaseModel):
    responses: list[TaskPublic]
