"""Immutable syntax tree nodes for propositional formulas."""

from dataclasses import dataclass


class Formula:
    """Base type for propositional formula nodes."""

    __slots__ = ()


@dataclass(frozen=True, slots=True)
class Variable(Formula):
    name: str


@dataclass(frozen=True, slots=True)
class Constant(Formula):
    value: bool


@dataclass(frozen=True, slots=True)
class Not(Formula):
    operand: Formula


@dataclass(frozen=True, slots=True)
class And(Formula):
    left: Formula
    right: Formula


@dataclass(frozen=True, slots=True)
class Or(Formula):
    left: Formula
    right: Formula


@dataclass(frozen=True, slots=True)
class Implies(Formula):
    left: Formula
    right: Formula


@dataclass(frozen=True, slots=True)
class Iff(Formula):
    left: Formula
    right: Formula
