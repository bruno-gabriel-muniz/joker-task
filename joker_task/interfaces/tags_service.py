from abc import ABC, abstractmethod
from typing import Sequence

from joker_task.db.models import (
    Tag,
    Task,
    User,
)
from joker_task.schemas import (
    TagSchema,
)


class TagServiceInterface(ABC):
    """
    Manage tags and their associations with tasks.

    Ensure that tag operations respect user ownership
    and the domain's naming constraints.
    """

    @abstractmethod
    async def get_or_create_tags(
        self, user: User, tags: Sequence[TagSchema] | None
    ) -> list[Tag]:
        """
        Retrieve existing tags or create missing ones.

        Reuse compatible tags belonging to the same user
        instead of creating unnecessary duplicates.

        Return the resulting collection of tags.

        Return an empty list when no tags are provided.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def collect_tag_by_id(self, user: User, id: int) -> Tag:
        """
        Retrieve a tag by its identifier.

        Ensure that the tag belongs to the provided user.

        Raise a not-found error if the tag does not exist
        or does not belong to the user.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def collect_tags(self, user: User) -> Sequence[Tag]:
        """
        Retrieve all tags belonging to the provided user.

        Return an empty collection when the user has no tags.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def check_tag_name_exists(
        self, user: User, name: str, id: int
    ) -> None:
        """
        Check whether a tag name conflicts with another
        tag belonging to the same user.

        Exclude the tag identified by id from the conflict
        verification.

        Raise a conflict error when the name is already
        in use by another tag.
        """
        pass  # pragma: no cover

    @abstractmethod
    async def update_tags_of_task(
        self,
        user: User,
        task: Task,
        tags_add: Sequence[TagSchema] | None,
        tags_remove: Sequence[TagSchema] | None,
    ) -> None:
        """
        Update the associations between a task and its tags.

        Add or remove associations according to the
        provided collections.

        Preserve associations that were not affected
        by the requested changes.

        Removing an association must not delete the tag.

        Do not commit the transaction.
        """
        pass  # pragma: no cover
