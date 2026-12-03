"""Propositional resolution and First-UIP conflict analysis."""

from cdcl_solver.deadline import check_deadline, check_each
from cdcl_solver.solver.state import SolverState
from cdcl_solver.solver.trace import TraceCallback, TraceEvent


def resolve_clauses(first: list[int], second: list[int], pivot: int) -> list[int]:
    """Resolve on a positive variable ID, retaining literals in first-seen order."""
    check_deadline()
    if type(pivot) is not int or pivot <= 0:
        raise ValueError("pivot must be a positive variable ID")

    if pivot in check_each(first) and -pivot in check_each(second):
        first_pivot = pivot
    elif -pivot in check_each(first) and pivot in check_each(second):
        first_pivot = -pivot
    else:
        raise ValueError(f"clauses must contain complementary literals for pivot {pivot}")

    return list(
        dict.fromkeys(
            literal
            for clause, removed in ((first, first_pivot), (second, -first_pivot))
            for literal in check_each(clause)
            if literal != removed
        )
    )


def analyze_conflict(
    state: SolverState, conflict_clause_index: int, *, trace: TraceCallback | None = None
) -> tuple[list[int], int]:
    """Return the First-UIP learned clause and its backjump level."""
    check_deadline()
    decision_level = state.decision_level
    if decision_level <= 0:
        raise ValueError("conflict analysis requires a positive decision level")
    if (
        type(conflict_clause_index) is not int
        or not 0 <= conflict_clause_index < len(state.clauses)
    ):
        raise ValueError("conflict clause index must identify an existing clause")

    learned_clause = list(dict.fromkeys(check_each(state.clauses[conflict_clause_index])))
    if any(
        state.values[abs(literal)] != (literal < 0) for literal in check_each(learned_clause)
    ):
        raise ValueError("conflict clause must be falsified by the current assignment")

    # Antecedents introduce only variables assigned before the pivot.
    trail = reversed(state.trail)
    while True:
        current_level_literals = {
            literal
            for literal in check_each(learned_clause)
            if state.levels[abs(literal)] == decision_level
        }
        if len(current_level_literals) == 1:
            break
        if not current_level_literals:
            raise ValueError("conflict has no literal at the current decision level")

        pivot = next(
            (abs(literal) for literal in check_each(trail) if -literal in current_level_literals),
            None,
        )
        if pivot is None:
            raise ValueError("no current-level resolution pivot found on the trail")

        reason_index = state.reasons[pivot]
        if reason_index is None or not 0 <= reason_index < len(state.clauses):
            raise ValueError(f"resolution pivot {pivot} has no valid antecedent clause")
        learned_clause = resolve_clauses(
            learned_clause, state.clauses[reason_index], pivot
        )
        if trace is not None:
            trace(
                TraceEvent("resolution", decision_level, clause=tuple(learned_clause), pivot=pivot)
            )

    uip_literal = next(iter(current_level_literals))
    if trace is not None:
        trace(TraceEvent("first_uip", decision_level, literal=-uip_literal))
    backjump_level = max(
        (state.levels[abs(literal)] for literal in check_each(learned_clause) if literal != uip_literal),
        default=0,
    )
    return learned_clause, backjump_level
