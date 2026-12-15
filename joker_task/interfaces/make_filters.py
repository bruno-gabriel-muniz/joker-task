from abc import ABC, abstractmethod
from typing import Any

from sqlalchemy import Select


class StrategyMakeFilterInterface(ABC):
    """
    Define a strategy for translating a filter into
    a SQLAlchemy query expression.

    Each strategy handles a specific filtering behavior
    independently of the task collector.
    """

    @abstractmethod
    def make(self, cur_filter: Select, values: Any, campo: str) -> Select:
        """
        Apply a filtering condition to the current query.

        Use the provided field and values according to
        the strategy's filtering behavior.

        Preserve previously applied query conditions.

        Return the resulting query without executing it.
        """
        pass  # pragma: no cover
