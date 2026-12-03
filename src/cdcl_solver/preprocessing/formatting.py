"""Format propositional syntax trees using Unicode notation."""

from cdcl_solver.deadline import check_deadline
from cdcl_solver.preprocessing.ast import (
    And,
    Constant,
    Formula,
    Iff,
    Implies,
    Not,
    Or,
    Variable,
)


def format_formula(formula: Formula) -> str:
    """Render a formula with grouping that preserves its syntax tree."""
    return _format_formula(formula, nested=False)


def _format_formula(formula: Formula, *, nested: bool = True) -> str:
    check_deadline()
    match formula:
        case Variable(name):
            return name
        case Constant(value):
            return "⊤" if value else "⊥"
        case Not(operand):
            return f"¬{_format_formula(operand)}"
        case And(left, right):
            symbol = "∧"
        case Or(left, right):
            symbol = "∨"
        case Implies(left, right):
            symbol = "→"
        case Iff(left, right):
            symbol = "↔"
        case _:
            raise TypeError(f"Unsupported formula type: {type(formula).__name__}")

    text = f"{_format_formula(left)} {symbol} {_format_formula(right)}"
    return f"({text})" if nested else text
