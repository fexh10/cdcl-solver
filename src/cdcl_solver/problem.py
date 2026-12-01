"""Represent, parse, and load propositional entailment problems."""

import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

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


def load_problem(path: str | Path) -> EntailmentProblem:
    """Read and parse an entailment problem from a JSON file."""
    problem, _ = load_problem_with_source(path)
    return problem


def load_problem_with_source(path: str | Path) -> tuple[EntailmentProblem, str]:
    """Load the parsed problem and retain the conclusion as written."""
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except OSError as error:
        raise ValueError(f"Cannot read input file {path!s}: {error}") from error
    except UnicodeError as error:
        raise ValueError(f"Cannot decode input file {path!s}: {error}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in {path!s}: {error}") from error

    if not isinstance(data, dict):
        raise ValueError("Input JSON must be an object")
    if "gamma" not in data:
        raise ValueError("Missing required field: gamma")
    if "conclusion" not in data:
        raise ValueError("Missing required field: conclusion")

    gamma = data["gamma"]
    conclusion = data["conclusion"]
    if not isinstance(gamma, list):
        raise ValueError("Field 'gamma' must be a list of strings")
    for index, premise in enumerate(gamma, start=1):
        if not isinstance(premise, str):
            raise ValueError(f"Field 'gamma' item {index} must be a string")
    if not isinstance(conclusion, str):
        raise ValueError("Field 'conclusion' must be a string")

    return parse_entailment_problem(gamma, conclusion), conclusion
