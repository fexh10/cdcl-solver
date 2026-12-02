"""Solve propositional entailment problems from the command line."""

import sys

from cdcl_solver.arg_parser import build_parser
from cdcl_solver.cli_trace import format_trace_event
from cdcl_solver.preprocessing.reduction import encode_entailment
from cdcl_solver.problem import load_problem as load_problem
from cdcl_solver.problem import load_problem_with_source
from cdcl_solver.solver.cdcl import CDCLSolver
from cdcl_solver.solver.heuristics import (
    BranchingHeuristic,
    FirstUnassignedHeuristic,
    VSIDSHeuristic,
)
from cdcl_solver.solver.trace import TraceEvent


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and handle an interruption from the user."""
    try:
        return _run(argv)
    except KeyboardInterrupt:
        return 130


def _run(argv: list[str] | None) -> int:
    """Solve the encoded problem and report whether the conclusion follows."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        problem, conclusion = load_problem_with_source(args.input)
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

        trace = None
        if args.trace:
            def write_trace(event: TraceEvent) -> None:
                print(format_trace_event(event, encoder.id_to_variable), file=sys.stderr)

            trace = write_trace

        solver = CDCLSolver(
            encoder.clauses, heuristic, num_variables=num_variables, trace=trace
        )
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
