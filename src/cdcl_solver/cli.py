"""Load an entailment problem from a JSON file."""

import argparse
import json
from pathlib import Path

from cdcl_solver.problem import EntailmentProblem, parse_entailment_problem


def load_problem(path: str | Path) -> EntailmentProblem:
    """Read and parse an entailment problem from a JSON file."""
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

    return parse_entailment_problem(gamma, conclusion)


def main(argv: list[str] | None = None) -> int:
    """Parse command-line arguments and load the input problem."""
    parser = argparse.ArgumentParser(description="Load a propositional entailment problem")
    parser.add_argument("-i", "--input", required=True, help="Path to the input JSON file")
    args = parser.parse_args(argv)

    try:
        load_problem(args.input)
    except ValueError as error:
        parser.error(str(error))

    return 0
