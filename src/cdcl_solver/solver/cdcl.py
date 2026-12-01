"""Conflict-driven clause learning for CNF satisfiability."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from cdcl_solver.solver.conflict_analysis import analyze_conflict
from cdcl_solver.solver.heuristics import BranchingHeuristic, VSIDSHeuristic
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


@dataclass(frozen=True, slots=True)
class SolveResult:
    """The SAT outcome, model keyed by variable ID, and search counters."""

    satisfiable: bool
    assignment: Mapping[int, bool] | None
    decisions: int
    conflicts: int
    learned_clauses: int


class CDCLSolver:
    """Solve a CNF with First-UIP clause learning and an injectable heuristic."""

    def __init__(
        self,
        clauses: list[list[int]],
        heuristic: BranchingHeuristic | None = None,
        *,
        num_variables: int | None = None,
    ) -> None:
        self.state = SolverState(clauses, num_variables=num_variables)
        self.heuristic = (
            heuristic if heuristic is not None else VSIDSHeuristic(self.state.num_variables)
        )
        self._result: SolveResult | None = None

    def solve(self) -> SolveResult:
        """Run the search and return its result, reusing it on later calls."""
        if self._result is not None:
            return self._result

        state = self.state
        decisions = conflicts = learned_clauses = 0
        assignment: Mapping[int, bool] | None = None
        conflict = propagate(state)

        while True:
            if conflict is not None:
                conflicts += 1
                if state.decision_level == 0:
                    break

                learned_clause, _, conflict = handle_conflict(state, conflict)
                learned_clauses += 1
                self.heuristic.on_learned_clause(learned_clause)
                continue

            if all(
                any(state.values[abs(literal)] == (literal > 0) for literal in clause)
                for clause in state.clauses
            ):
                assignment = MappingProxyType(
                    {
                        variable: state.values[variable] is True
                        for variable in range(1, state.num_variables + 1)
                    }
                )
                break

            literal = self.heuristic.select_literal(state)
            if type(literal) is not int or not 1 <= abs(literal) <= state.num_variables:
                raise ValueError(f"branching heuristic returned an invalid literal: {literal!r}")
            if state.values[abs(literal)] is not None:
                raise ValueError(f"branching heuristic selected assigned variable {abs(literal)}")

            state.new_decision_level()
            if not state.enqueue(literal):
                raise RuntimeError(f"cannot assign decision literal {literal}")
            decisions += 1
            conflict = propagate(state)

        self._result = SolveResult(
            satisfiable=assignment is not None,
            assignment=assignment,
            decisions=decisions,
            conflicts=conflicts,
            learned_clauses=learned_clauses,
        )
        return self._result
