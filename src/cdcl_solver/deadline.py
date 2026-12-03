"""Cooperative execution deadlines for preprocessing and solving."""

import time
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar


class SolverTimeoutError(TimeoutError):
    """The solver did not finish within its execution budget."""


_active_deadline: ContextVar[float | None] = ContextVar("solver_deadline", default=None)


@contextmanager
def execution_deadline(deadline: float | None) -> Iterator[float | None]:
    """Use a monotonic deadline for this scope without extending an outer deadline."""
    current = _active_deadline.get()
    if deadline is None or (current is not None and current <= deadline):
        yield current
        return

    token = _active_deadline.set(deadline)
    try:
        yield deadline
    finally:
        _active_deadline.reset(token)


def check_deadline() -> None:
    deadline = _active_deadline.get()
    if deadline is not None and time.monotonic() >= deadline:
        raise SolverTimeoutError("The solver exceeded the execution time limit.")


def check_each[T](items: Iterable[T]) -> Iterable[T]:
    """Check the deadline for each item when a deadline is configured."""
    if _active_deadline.get() is None:
        return items

    def checked_items() -> Iterator[T]:
        for item in items:
            check_deadline()
            yield item

    return checked_items()
