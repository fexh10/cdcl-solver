"""FastAPI entry point for solving propositional entailment problems."""

from fastapi import FastAPI, HTTPException, status

from backend.schemas import SolveRequest, SolveResponse, SolveStatistics
from cdcl_solver.preprocessing.reduction import encode_entailment
from cdcl_solver.problem import parse_entailment_problem
from cdcl_solver.solver.cdcl import CDCLSolver
from cdcl_solver.solver.heuristics import FirstUnassignedHeuristic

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
    result = CDCLSolver(encoder.clauses, heuristic, num_variables=num_variables).solve()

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
    )
