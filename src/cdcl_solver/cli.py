"""Solve propositional entailment problems from the command line."""

import argparse
import json
from pathlib import Path

from cdcl_solver.preprocessing.reduction import encode_entailment
from cdcl_solver.problem import EntailmentProblem, parse_entailment_problem
from cdcl_solver.solver.cdcl import CDCLSolver
from cdcl_solver.solver.heuristics import (
    BranchingHeuristic,
    FirstUnassignedHeuristic,
    VSIDSHeuristic,
)
from cdcl_solver.solver.propagation import propagate
from cdcl_solver.solver.state import SolverState


def load_problem(path: str | Path) -> EntailmentProblem:
    """Read and parse an entailment problem from a JSON file."""
    problem, _ = _load_problem_with_source(path)
    return problem


def _load_problem_with_source(path: str | Path) -> tuple[EntailmentProblem, str]:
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


def run_initial_propagation(problem: EntailmentProblem) -> tuple[SolverState, int | None]:
    """Encode a problem and propagate its initial unit clauses."""
    encoder = encode_entailment(problem)
    num_variables = len(encoder.variable_to_id) + len(encoder.auxiliary_ids)
    state = SolverState(encoder.clauses, num_variables=num_variables)
    return state, propagate(state)


def main(argv: list[str] | None = None) -> int:
    """Solve the encoded problem and report whether the conclusion follows."""
    parser = argparse.ArgumentParser(description="Analyze a propositional entailment problem")
    parser.add_argument("-i", "--input", required=True, help="Path to the input JSON file")
    parser.add_argument("-H", "--heuristic", choices=("vsids", "first"), default="vsids")
    args = parser.parse_args(argv)

    try:
        problem, conclusion = _load_problem_with_source(args.input)
    except ValueError as error:
        parser.error(str(error))

    try:
        encoder = encode_entailment(problem)
        num_variables = len(encoder.variable_to_id) + len(encoder.auxiliary_ids)
        heuristic: BranchingHeuristic
        if args.heuristic == "vsids":
            heuristic = VSIDSHeuristic(num_variables)
        else:
            heuristic = FirstUnassignedHeuristic()

        solver = CDCLSolver(encoder.clauses, heuristic, num_variables=num_variables)
        result = solver.solve()
    except (ValueError, RuntimeError) as error:
        parser.exit(1, f"{parser.prog}: error: {error}\n")

    if not result.satisfiable:
        print(f"Γ ⊨ {conclusion}")
        print("S: UNSAT")
        return 0

    assignment = result.assignment
    if assignment is None:
        parser.exit(1, f"{parser.prog}: error: SAT solver returned no assignment\n")

    print(f"Γ ⊭ {conclusion}")
    print("S: SAT")
    print("\nCounterexample:")
    for name, variable in sorted(encoder.variable_to_id.items()):
        print(f"  {name} = {assignment[variable]}")
    return 0
