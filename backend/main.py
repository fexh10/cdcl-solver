"""FastAPI entry point for solving propositional entailment problems."""

import re
import time
from math import isfinite
from os import getenv
from pathlib import Path

from fastapi import FastAPI, HTTPException, status

from backend.schemas import CNFEncoding, SolveRequest, SolveResponse, SolveStatistics
from cdcl_solver.deadline import SolverTimeoutError, check_deadline, check_each, execution_deadline
from cdcl_solver.preprocessing.formatting import format_formula
from cdcl_solver.preprocessing.reduction import encode_entailment
from cdcl_solver.problem import parse_entailment_problem
from cdcl_solver.solver.cdcl import CDCLSolver
from cdcl_solver.solver.heuristics import FirstUnassignedHeuristic
from cdcl_solver.solver.trace import TraceCallback, TraceEvent


_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


def _read_timeout_from_env_file() -> str | None:
    try:
        lines = _ENV_FILE.read_text(encoding="utf-8-sig").splitlines()
    except FileNotFoundError:
        return None

    value = None
    for line in lines:
        key, separator, raw_value = line.strip().removeprefix("export ").partition("=")
        if separator and key.strip() == "SOLVER_TIMEOUT_SECONDS":
            value = re.split(r"\s+#", raw_value, maxsplit=1)[0].strip()
            if len(value) >= 2 and value[0] in "'\"" and value[-1] == value[0]:
                value = value[1:-1]
    return value


def _read_solver_timeout() -> float | None:
    value = getenv("SOLVER_TIMEOUT_SECONDS")
    if value is None:
        value = _read_timeout_from_env_file()
    if value is None:
        return None

    message = "SOLVER_TIMEOUT_SECONDS must be a finite positive number."
    try:
        seconds = float(value)
    except ValueError as error:
        raise ValueError(message) from error
    if not isfinite(seconds) or seconds <= 0:
        raise ValueError(message)
    return seconds


MAX_TRACE_EVENTS = int(getenv("CDCL_TRACE_MAX_EVENTS", "10000"))
if MAX_TRACE_EVENTS < 0:
    raise ValueError("CDCL_TRACE_MAX_EVENTS must be nonnegative")
SOLVER_TIMEOUT_SECONDS = _read_solver_timeout()

app = FastAPI(title="CDCL Solver API")


@app.post("/api/solve")
def solve(request: SolveRequest) -> SolveResponse:
    """Solve the premises together with the negation of the conclusion."""
    timeout = SOLVER_TIMEOUT_SECONDS
    deadline = None if timeout is None else time.monotonic() + timeout
    try:
        with execution_deadline(deadline):
            check_deadline()
            response = _solve(request)
            check_deadline()
            return response
    except SolverTimeoutError as error:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail={"code": "SOLVER_TIMEOUT", "message": str(error)},
        ) from error


def _solve(request: SolveRequest) -> SolveResponse:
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
                variable: f"τ{variable}" for variable in check_each(encoder.auxiliary_ids)
            },
            auxiliary_definitions={
                variable: format_formula(formula)
                for formula, variable in check_each(encoder.subformula_ids.items())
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
            name: assignment[variable]
            for name, variable in check_each(encoder.variable_to_id.items())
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


if getenv("VERCEL") == "1":
    # Vercel promotes this frontend build to its CDN.
    app.frontend(
        "/", directory=Path(__file__).resolve().parents[1] / "frontend" / "dist", fallback=None
    )
