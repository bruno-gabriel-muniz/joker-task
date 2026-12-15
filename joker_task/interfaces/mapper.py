from abc import ABC, abstractmethod
from typing import Sequence

from joker_task.db.models import (
    Filter,
    Tag,
    Task,
    TaskOccurrence,
    User,
    View,
    Workbench,
)
from joker_task.schemas import (
    FilterPublic,
    TagPublic,
    TaskPublic,
    UserPublic,
    ViewPublic,
    ViewResult,
    ViewSoft,
    WorkbenchPublic,
)


class MapperInterface(ABC):
    """
    Convert database models and service results into
    public API schemas.

    Centralize representation logic and prevent direct
    exposure of internal persistence structures.

    Mappers must not access the database, modify domain
    objects or execute business rules.
    """

    @staticmethod
    @abstractmethod
    def map_user_public(user_db: User) -> UserPublic:
        """
        Convert a user model into its public representation.

        Exclude passwords, password hashes and other
        sensitive authentication information.
        """
        pass  # pragma: no cover

    @staticmethod
    @abstractmethod
    def map_task_public(
        task_db: Task, occurrences: Sequence[TaskOccurrence] | None = None
    ) -> TaskPublic:
        """
        Convert a task model into its public representation.

        Map its attributes, associations and available
        occurrence information.

        Represent occurrences according to the public schema,
        using their dates and completion states.

        Do not retrieve missing relationships from the database.
        """
        pass  # pragma: no cover

    @staticmethod
    @abstractmethod
    def map_tag_public(tag_db: Tag) -> TagPublic:
        """
        Convert a tag model into its public representation.

        Expose only attributes defined by the public schema.
        """
        pass  # pragma: no cover

    @staticmethod
    @abstractmethod
    def map_workbench_public(workbench_db: Workbench) -> WorkbenchPublic:
        """
        Convert a workbench model into its public representation.

        Preserve its organizational configuration according
        to the public schema.
        """
        pass  # pragma: no cover

    @staticmethod
    @abstractmethod
    def map_view_public(view_db: View) -> ViewPublic:
        """
        Convert a view model into its public representation.

        Include the filtering configuration required
        by the public schema.
        """
        pass  # pragma: no cover

    @staticmethod
    @abstractmethod
    def map_view_soft(view_db: View) -> ViewSoft:
        """
        Convert a view model into a simplified representation.

        Include only the attributes required by ViewSoft,
        avoiding unnecessary filtering details.
        """
        pass  # pragma: no cover

    @staticmethod
    @abstractmethod
    def map_view_result(result: dict[int, list[Task]]) -> ViewResult:
        """
        Convert the result of applying a view into
        its public representation.

        Preserve the association between filter identifiers
        and their corresponding task collections.

        Convert collected tasks into public task schemas.
        """
        pass  # pragma: no cover

    @staticmethod
    @abstractmethod
    def map_filter_public(filter_db: Filter) -> FilterPublic:
        """
        Convert a filter model into its public representation.

        Preserve its filtering configuration according
        to the public schema.
        """
        pass  # pragma: no cover
