"""Represent and parse propositional entailment problems."""

from collections.abc import Sequence
from dataclasses import dataclass

from cdcl_solver.preprocessing.ast import Formula
from cdcl_solver.preprocessing.lexer import LexerError
from cdcl_solver.preprocessing.parser import ParseError, parse_formula


@dataclass(frozen=True, slots=True)
class EntailmentProblem:
    """Premises and conclusion of a propositional entailment problem."""

    premises: tuple[Formula, ...]
    conclusion: Formula


def parse_entailment_problem(premises: Sequence[str], conclusion: str) -> EntailmentProblem:
    """Parse premises and conclusion, identifying invalid input formulas."""
    parsed_premises: list[Formula] = []
    for index, source in enumerate(premises, start=1):
        try:
            parsed_premises.append(parse_formula(source))
        except (LexerError, ParseError) as error:
            raise ValueError(
                f"Invalid premise {index} ({source!r}): {error}"
            ) from error

    try:
        parsed_conclusion = parse_formula(conclusion)
    except (LexerError, ParseError) as error:
        raise ValueError(f"Invalid conclusion ({conclusion!r}): {error}") from error

    return EntailmentProblem(tuple(parsed_premises), parsed_conclusion)
