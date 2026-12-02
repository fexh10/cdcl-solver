"""FastAPI entry point for solving propositional entailment problems."""

from os import getenv

from fastapi import FastAPI, HTTPException, status

from backend.schemas import CNFEncoding, SolveRequest, SolveResponse, SolveStatistics
from cdcl_solver.preprocessing.formatting import format_formula
from cdcl_solver.preprocessing.reduction import encode_entailment
from cdcl_solver.problem import parse_entailment_problem
from cdcl_solver.solver.cdcl import CDCLSolver
from cdcl_solver.solver.heuristics import FirstUnassignedHeuristic
from cdcl_solver.solver.trace import TraceCallback, TraceEvent

MAX_TRACE_EVENTS = int(getenv("CDCL_TRACE_MAX_EVENTS", "10000"))
if MAX_TRACE_EVENTS < 0:
    raise ValueError("CDCL_TRACE_MAX_EVENTS must be nonnegative")

app = FastAPI(title="CDCL Solver API")


@app.post("/api/solve")
def solve(request: SolveRequest) -> SolveResponse:
    """Solve the premises together with the negation of the conclusion."""
    try:
        problem = parse_entailment_problem(request.gamma, request.conclusion)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)
        ) from error

    encoder = encode_entailment(problem)
    num_variables = len(encoder.variable_to_id) + len(encoder.auxiliary_ids)
    heuristic = FirstUnassignedHeuristic() if request.heuristic == "first" else None

    cnf = None
    if request.show_cnf or request.trace:
        cnf = CNFEncoding(
            clauses=encoder.clauses,
            variables=encoder.id_to_variable | {
                variable: f"τ{variable}" for variable in encoder.auxiliary_ids
            },
            auxiliary_definitions={
                variable: format_formula(formula)
                for formula, variable in encoder.subformula_ids.items()
            },
        )

    trace_events: list[TraceEvent] | None = None
    trace_callback: TraceCallback | None = None
    trace_truncated = False
    if request.trace:
        events: list[TraceEvent] = []

        def collect_trace(event: TraceEvent) -> None:
            nonlocal trace_truncated
            if len(events) < MAX_TRACE_EVENTS:
                events.append(event)
            else:
                trace_truncated = True

        trace_events = events
        trace_callback = collect_trace

    result = CDCLSolver(
        encoder.clauses, heuristic, num_variables=num_variables, trace=trace_callback
    ).solve()

    assignment = result.assignment
    counterexample = None
    if assignment is not None:
        counterexample = {
            name: assignment[variable] for name, variable in encoder.variable_to_id.items()
        }

    return SolveResponse(
        status="SAT" if result.satisfiable else "UNSAT",
        entails=not result.satisfiable,
        counterexample=counterexample,
        statistics=SolveStatistics(
            decisions=result.decisions,
            conflicts=result.conflicts,
            learned_clauses=result.learned_clauses,
        ),
        trace=trace_events,
        trace_variables=cnf.variables if request.trace and cnf is not None else None,
        trace_truncated=trace_truncated,
        cnf=cnf,
    )
