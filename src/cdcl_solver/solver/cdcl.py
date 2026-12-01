"""Conflict handling for the CDCL solver."""

from cdcl_solver.solver.conflict_analysis import analyze_conflict
from cdcl_solver.solver.propagation import propagate
from cdcl_solver.solver.state import SolverState


def handle_conflict(
    state: SolverState, conflict_clause_index: int
) -> tuple[list[int], int, int | None]:
    """Handle a positive-level conflict and return the clause, level, and next conflict."""
    learned_clause, backjump_level = analyze_conflict(state, conflict_clause_index)

    learned_clause_index = len(state.clauses)
    state.clauses.append(learned_clause)
    state.backtrack(backjump_level)

    unassigned_literals = [literal for literal in learned_clause if state.values[abs(literal)] is None]
    if len(unassigned_literals) != 1 or any( state.values[abs(literal)] == (literal > 0) for literal in learned_clause):
        raise RuntimeError("learned clause must be unit after backjumping")

    asserting_literal = unassigned_literals[0]
    if not state.enqueue(asserting_literal, reason=learned_clause_index):
        raise RuntimeError(f"cannot assign asserting literal {asserting_literal}")

    next_conflict = propagate(state)
    return learned_clause, backjump_level, next_conflict
