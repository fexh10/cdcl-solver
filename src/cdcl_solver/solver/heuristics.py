"""Branching heuristics for choosing the next decision literal."""

from abc import ABC, abstractmethod
from collections.abc import Sequence

from cdcl_solver.deadline import check_each
from cdcl_solver.solver.state import SolverState


class BranchingHeuristic(ABC):
    """Select a signed decision literal, or None when all variables are assigned."""

    @abstractmethod
    def select_literal(self, state: SolverState) -> int | None:
        """Return the next decision literal, or None when all variables are assigned."""

    def on_learned_clause(self, learned_clause: Sequence[int]) -> None:
        """Receive a learned clause without changing the heuristic by default."""


class FirstUnassignedHeuristic(BranchingHeuristic):
    """Choose the smallest unassigned variable with a positive literal."""

    def select_literal(self, state: SolverState) -> int | None:
        for variable in check_each(range(1, state.num_variables + 1)):
            if state.values[variable] is None:
                return variable
        return None


class VSIDSHeuristic(BranchingHeuristic):
    """Choose an unassigned variable with the highest learned-clause activity."""

    def __init__(self, num_variables: int, decay_factor: float = 0.95) -> None:
        if num_variables < 0:
            raise ValueError("num_variables must be nonnegative")
        if not 0 < decay_factor <= 1:
            raise ValueError("decay_factor must be in (0, 1]")

        self.activity = [0.0] * (num_variables + 1)
        self.decay_factor = decay_factor

    def update_activity(self, learned_clause: Sequence[int]) -> None:
        """Increase each variable's activity once for this learned clause."""
        variables = {abs(literal) for literal in check_each(learned_clause)}
        if any(variable == 0 or variable >= len(self.activity) for variable in check_each(variables)):
            raise ValueError("learned clause contains an invalid variable")
        for variable in check_each(variables):
            self.activity[variable] += 1.0

    def decay_activity(self) -> None:
        """Apply one activity decay step."""
        for variable in check_each(range(1, len(self.activity))):
            self.activity[variable] *= self.decay_factor

    def on_learned_clause(self, learned_clause: Sequence[int]) -> None:
        """Increase activity for the learned clause, then decay all scores."""
        self.update_activity(learned_clause)
        self.decay_activity()

    def select_literal(self, state: SolverState) -> int | None:
        if state.num_variables >= len(self.activity):
            raise ValueError("activity scores must cover all variables in the state")

        best_variable = None
        for variable in check_each(range(1, state.num_variables + 1)):
            if state.values[variable] is None and (
                best_variable is None
                or self.activity[variable] > self.activity[best_variable]
            ):
                best_variable = variable
        return best_variable
