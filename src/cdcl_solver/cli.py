"""Load, encode, and initially propagate an entailment problem."""

import argparse
import json
from pathlib import Path

from cdcl_solver.preprocessing.reduction import encode_entailment
from cdcl_solver.problem import EntailmentProblem, parse_entailment_problem
from cdcl_solver.solver.heuristics import (
    BranchingHeuristic,
    FirstUnassignedHeuristic,
    VSIDSHeuristic,
)
from cdcl_solver.solver.propagation import propagate
from cdcl_solver.solver.state import SolverState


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


def run_initial_propagation(problem: EntailmentProblem) -> tuple[SolverState, int | None]:
    """Encode a problem and propagate its initial unit clauses."""
    encoder = encode_entailment(problem)
    num_variables = len(encoder.variable_to_id) + len(encoder.auxiliary_ids)
    state = SolverState(encoder.clauses, num_variables=num_variables)
    return state, propagate(state)


def main(argv: list[str] | None = None) -> int:
    """Prepare the solver state and select a possible next decision literal."""
    parser = argparse.ArgumentParser(description="Analyze a propositional entailment problem")
    parser.add_argument("-i", "--input", required=True, help="Path to the input JSON file")
    parser.add_argument("--heuristic", choices=("vsids", "first"), default="vsids")
    args = parser.parse_args(argv)

    try:
        problem = load_problem(args.input)
    except ValueError as error:
        parser.error(str(error))

    state, conflict = run_initial_propagation(problem)
    heuristic: BranchingHeuristic
    if args.heuristic == "vsids":
        heuristic = VSIDSHeuristic(state.num_variables)
    else:
        heuristic = FirstUnassignedHeuristic()

    if conflict is None:
        next_literal = heuristic.select_literal(state)

    return 0
