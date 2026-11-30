"""Internal state of a CDCL SAT solver."""


class SolverState:
    """Hold the clause database, assignments, and propagation trail.

    Variable IDs index the assignment arrays directly; index 0 is unused.
    A reason is a clause index, or ``None`` for a decision or unassigned variable.
    """

    def __init__(
        self, clauses: list[list[int]], num_variables: int | None = None
    ) -> None:
        inferred_count = max(
            (abs(literal) for clause in clauses for literal in clause), default=0
        )
        if num_variables is None:
            num_variables = inferred_count
        elif num_variables < inferred_count or num_variables < 0:
            raise ValueError("num_variables must cover all variables in clauses")

        self.clauses = clauses
        self.num_variables = num_variables
        self.values: list[bool | None] = [None] * (num_variables + 1)
        self.levels: list[int] = [-1] * (num_variables + 1)
        self.reasons: list[int | None] = [None] * (num_variables + 1)
        self.trail: list[int] = []
        self.trail_limits: list[int] = []
        self.decision_level = 0
        self.propagation_head = 0
