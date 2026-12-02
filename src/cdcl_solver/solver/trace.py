"""Structured events emitted during a traced CDCL search."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal


type TraceKind = Literal[
    "initial_propagation",
    "decision_level",
    "decision",
    "propagation",
    "conflict",
    "resolution",
    "first_uip",
    "learned_clause",
    "backjump",
    "asserting",
    "outcome",
]


@dataclass(frozen=True, slots=True)
class TraceEvent:
    """A search event with signed literals and immutable clause snapshots.

    ``level`` is the source level for a backjump. An assignment event carries
    its signed literal and, when inferred, its antecedent in ``clause``.
    A resolution event carries the positive pivot ID and the resulting clause.
    The First-UIP literal has the sign it had on the trail.
    """

    kind: TraceKind
    level: int
    literal: int | None = None
    clause: tuple[int, ...] = ()
    pivot: int | None = None
    target_level: int | None = None
    satisfiable: bool | None = None


type TraceCallback = Callable[[TraceEvent], None]
