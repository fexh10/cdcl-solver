"""Unit propagation by scanning the clause database."""

from cdcl_solver.deadline import check_deadline, check_each
from cdcl_solver.solver.state import SolverState
from cdcl_solver.solver.trace import TraceCallback, TraceEvent


def propagate(state: SolverState, *, trace: TraceCallback | None = None) -> int | None:
    """Infer unit literals until no more remain, or return a conflicting clause index."""
    while True:
        check_deadline()
        unit: tuple[int, int] | None = None
        for clause_index, clause in enumerate(check_each(state.clauses)):
            unassigned_literal = 0
            unassigned_count = 0
            satisfied = False

            for literal in check_each(clause):
                value = state.values[abs(literal)]
                if value is None:
                    unassigned_count += 1
                    unassigned_literal = literal
                elif value == (literal > 0):
                    satisfied = True
                    break

            if satisfied:
                continue
            if unassigned_count == 0:
                return clause_index
            if unassigned_count == 1 and unit is None:
                unit = (unassigned_literal, clause_index)

        if unit is None:
            state.propagation_head = len(state.trail)
            return None

        literal, clause_index = unit
        state.enqueue(literal, reason=clause_index)
        if trace is not None:
            trace(
                TraceEvent(
                    "propagation",
                    state.decision_level,
                    literal=literal,
                    clause=tuple(state.clauses[clause_index]),
                )
            )
