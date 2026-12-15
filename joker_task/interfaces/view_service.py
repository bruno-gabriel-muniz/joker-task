from abc import ABC, abstractmethod
from typing import Sequence

from joker_task.db.models import (
    Filter,
    Task,
    User,
    View,
)
from joker_task.schemas import (
    FilterSchema,
    ViewSchema,
    ViewUpdate,
)


class ViewServiceInterface(ABC):
    """
    Manage reusable collections of task filters.

    Views allow users to retrieve tasks through previously
    defined filtering configurations.

    Delegate task retrieval and filtering to the
    task collector.

    Ensure that views and their filters respect user ownership.
    """

    @abstractmethod
    async def create_view(self, user: User, view_schema: ViewSchema) -> View:
        """
        Create a view belonging to the provided user.

        Initialize the view according to the provided schema,
        including its filtering configuration.

        Return the created view.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def list_views(self, user: User) -> Sequence[View]:
        """
        Retrieve all views belonging to the provided user.

        Return an empty collection when no views exist.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def get_view_by_id(self, user: User, id_view: int) -> View:
        """
        Retrieve a view by its identifier.

        Ensure that the view belongs to the provided user.

        Raise a not-found error if the view does not exist
        or does not belong to the user.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def apply_view(
        self, user: User, id_view: int
    ) -> dict[int, list[Task]]:
        """
        Apply the filters associated with the requested view.

        Ensure that the view belongs to the provided user.

        Return a dictionary mapping each filter identifier
        to its corresponding collection of tasks.

        Delegate task retrieval to the task collector.

        Do not modify tasks or filter definitions.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def update_view(
        self, user: User, id_view: int, view: ViewUpdate
    ) -> View:
        """
        Update an existing view belonging to the user.

        Apply the requested changes while preserving
        attributes that were not explicitly updated.

        Return the updated view.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def create_view_filter(
        self, user: User, id_view: int, filter_schema: FilterSchema
    ) -> Filter:
        """
        Create a filter associated with an existing view.

        Ensure that the parent view belongs to the user.

        Initialize the filter using the provided schema.

        Return the created filter.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def update_view_filter(
        self,
        user: User,
        id_view: int,
        id_filter: int,
        filter_schema: FilterSchema,
    ) -> Filter:
        """
        Update a filter associated with the requested view.

        Ensure that the view belongs to the user and that
        the filter belongs to the specified view.

        Apply the provided filtering configuration.

        Return the updated filter.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def delete_view_filter(
        self, user: User, id_view: int, id_filter: int
    ) -> None:
        """
        Delete a filter associated with the requested view.

        Ensure that the view belongs to the user and that
        the filter belongs to the specified view.

        Do not delete the parent view or matching tasks.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def delete_view(self, user: User, id_view: int) -> None:
        """
        Delete a view belonging to the provided user.

        Remove its associated filtering configuration.

        Do not delete tasks collected through the view.
        """
        pass  # pragma: no cover
