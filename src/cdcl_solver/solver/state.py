"""Internal state of a CDCL SAT solver."""

from cdcl_solver.deadline import check_each


class SolverState:
    """Hold the clause database, assignments, and propagation trail.

    Variable IDs index the assignment arrays directly; index 0 is unused.
    A reason is a clause index, or ``None`` for a decision or unassigned variable.
    """

    def __init__(
        self, clauses: list[list[int]], num_variables: int | None = None
    ) -> None:
        inferred_count = max(
            (abs(literal) for clause in check_each(clauses) for literal in check_each(clause)),
            default=0,
        )
        if num_variables is None:
            num_variables = inferred_count
        elif num_variables < inferred_count or num_variables < 0:
            raise ValueError("num_variables must cover all variables in clauses")

        self.clauses = [list(dict.fromkeys(check_each(clause))) for clause in check_each(clauses)]
        self.num_variables = num_variables
        self.values: list[bool | None] = [None] * (num_variables + 1)
        self.levels: list[int] = [-1] * (num_variables + 1)
        self.reasons: list[int | None] = [None] * (num_variables + 1)
        self.trail: list[int] = []
        self.trail_limits: list[int] = []
        self.decision_level = 0
        self.propagation_head = 0

    def enqueue(self, literal: int, reason: int | None = None) -> bool:
        """Assign a literal at the current level, or check an existing assignment."""
        if type(literal) is not int or literal == 0 or abs(literal) > self.num_variables:
            raise ValueError("literal must reference a variable in the solver state")

        variable = abs(literal)
        value = literal > 0
        if self.values[variable] is not None:
            return self.values[variable] == value

        self.values[variable] = value
        self.levels[variable] = self.decision_level
        self.reasons[variable] = reason
        self.trail.append(literal)
        return True

    def new_decision_level(self) -> None:
        """Mark where assignments at the next decision level begin."""
        self.trail_limits.append(len(self.trail))
        self.decision_level += 1

    def backtrack(self, target_level: int) -> None:
        """Discard assignments above ``target_level``."""
        if (
            type(target_level) is not int
            or target_level < 0
            or target_level > self.decision_level
        ):
            raise ValueError("target_level must be an existing decision level")
        if target_level == self.decision_level:
            return

        trail_start = self.trail_limits[target_level]
        for literal in check_each(self.trail[trail_start:]):
            variable = abs(literal)
            self.values[variable] = None
            self.levels[variable] = -1
            self.reasons[variable] = None

        del self.trail[trail_start:]
        del self.trail_limits[target_level:]
        self.decision_level = target_level
        self.propagation_head = min(self.propagation_head, len(self.trail))
