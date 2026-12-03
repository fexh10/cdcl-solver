"""Conflict-driven clause learning for CNF satisfiability."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from cdcl_solver.deadline import check_deadline, check_each, execution_deadline
from cdcl_solver.solver.conflict_analysis import analyze_conflict
from cdcl_solver.solver.heuristics import BranchingHeuristic, VSIDSHeuristic
from cdcl_solver.solver.propagation import propagate
from cdcl_solver.solver.state import SolverState
from cdcl_solver.solver.trace import TraceCallback, TraceEvent


def handle_conflict(
    state: SolverState, conflict_clause_index: int, *, trace: TraceCallback | None = None
) -> tuple[list[int], int, int | None]:
    """Handle a positive-level conflict and return the clause, level, and next conflict."""
    learned_clause, backjump_level = analyze_conflict(state, conflict_clause_index, trace=trace)

    learned_clause_index = len(state.clauses)
    state.clauses.append(learned_clause)
    source_level = state.decision_level
    if trace is not None:
        trace(TraceEvent("learned_clause", source_level, clause=tuple(learned_clause)))
    state.backtrack(backjump_level)
    if trace is not None:
        trace(TraceEvent("backjump", source_level, target_level=backjump_level))

    unassigned_literals = [
        literal for literal in check_each(learned_clause) if state.values[abs(literal)] is None
    ]
    if len(unassigned_literals) != 1 or any(
        state.values[abs(literal)] == (literal > 0) for literal in check_each(learned_clause)
    ):
        raise RuntimeError("learned clause must be unit after backjumping")

    asserting_literal = unassigned_literals[0]
    if not state.enqueue(asserting_literal, reason=learned_clause_index):
        raise RuntimeError(f"cannot assign asserting literal {asserting_literal}")
    if trace is not None:
        trace(
            TraceEvent(
                "asserting",
                backjump_level,
                literal=asserting_literal,
                clause=tuple(learned_clause),
            )
        )

    next_conflict = propagate(state, trace=trace)
    return learned_clause, backjump_level, next_conflict


@dataclass(frozen=True, slots=True)
class SolveResult:
    """The SAT outcome, model keyed by variable ID, and search counters."""

    satisfiable: bool
    assignment: Mapping[int, bool] | None
    decisions: int
    conflicts: int
    learned_clauses: int


class CDCLSolver:
    """Solve a CNF with First-UIP clause learning and an injectable heuristic.

    The optional trace callback receives events as they occur during the search.
    The optional deadline is an absolute timestamp measured by time.monotonic().
    """

    def __init__(
        self,
        clauses: list[list[int]],
        heuristic: BranchingHeuristic | None = None,
        *,
        num_variables: int | None = None,
        trace: TraceCallback | None = None,
        deadline: float | None = None,
    ) -> None:
        with execution_deadline(deadline) as effective_deadline:
            self._deadline = effective_deadline
            check_deadline()
            self.state = SolverState(clauses, num_variables=num_variables)
            self.heuristic = (
                heuristic if heuristic is not None else VSIDSHeuristic(self.state.num_variables)
            )
            check_deadline()
        self._trace = trace
        self._result: SolveResult | None = None

    def solve(self) -> SolveResult:
        """Run the search and return its result, reusing it on later calls."""
        if self._result is not None:
            return self._result

        with execution_deadline(self._deadline) as effective_deadline:
            self._deadline = effective_deadline
            self._result = self._search()
        return self._result

    def _search(self) -> SolveResult:
        check_deadline()
        state = self.state
        trace = self._trace
        decisions = conflicts = learned_clauses = 0
        assignment: Mapping[int, bool] | None = None
        if trace is not None:
            trace(TraceEvent("initial_propagation", state.decision_level))
        conflict = propagate(state, trace=trace)

        while True:
            check_deadline()
            if conflict is not None:
                conflicts += 1
                if trace is not None:
                    trace(
                        TraceEvent(
                            "conflict", state.decision_level, clause=tuple(state.clauses[conflict])
                        )
                    )
                if state.decision_level == 0:
                    break

                learned_clause, _, conflict = handle_conflict(state, conflict, trace=trace)
                learned_clauses += 1
                self.heuristic.on_learned_clause(learned_clause)
                continue

            if all(
                any(state.values[abs(literal)] == (literal > 0) for literal in check_each(clause))
                for clause in check_each(state.clauses)
            ):
                assignment = MappingProxyType(
                    {
                        variable: state.values[variable] is True
                        for variable in check_each(range(1, state.num_variables + 1))
                    }
                )
                break

            literal = self.heuristic.select_literal(state)
            if type(literal) is not int or not 1 <= abs(literal) <= state.num_variables:
                raise ValueError(f"branching heuristic returned an invalid literal: {literal!r}")
            if state.values[abs(literal)] is not None:
                raise ValueError(f"branching heuristic selected assigned variable {abs(literal)}")

            state.new_decision_level()
            if trace is not None:
                trace(TraceEvent("decision_level", state.decision_level))
            if not state.enqueue(literal):
                raise RuntimeError(f"cannot assign decision literal {literal}")
            decisions += 1
            if trace is not None:
                trace(TraceEvent("decision", state.decision_level, literal=literal))
            conflict = propagate(state, trace=trace)

        result = SolveResult(
            satisfiable=assignment is not None,
            assignment=assignment,
            decisions=decisions,
            conflicts=conflicts,
            learned_clauses=learned_clauses,
        )
        check_deadline()
        if trace is not None:
            trace(
                TraceEvent("outcome", state.decision_level, satisfiable=result.satisfiable)
            )
        return result
