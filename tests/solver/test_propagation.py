import pytest

from cdcl_solver.solver.propagation import propagate
from cdcl_solver.solver.state import SolverState
from cdcl_solver.solver.trace import TraceEvent


def test_no_unit_clauses():
    state = SolverState([[1, 2], [-1, 3]])

    assert propagate(state) is None
    assert state.trail == []

def test_initial_unit_propagation_at_level_zero():
    state = SolverState([[-1]])

    assert propagate(state) is None
    assert state.trail == [-1]
    assert state.levels[1] == 0
    assert state.reasons[1] == 0
    assert state.propagation_head == 1


def test_duplicate_literal_is_normalized_and_propagated():
    clauses = [[2, -2], [1, 1]]
    state = SolverState(clauses)

    assert state.clauses == [[2, -2], [1]]
    assert clauses == [[2, -2], [1, 1]]
    assert propagate(state) is None
    assert state.trail == [1]
    assert state.reasons[1] == 1


def test_chained_unit_propagation():
    state = SolverState([[-2, 3], [-1, 2], [1]])

    assert propagate(state) is None
    assert state.trail == [1, 2, 3]
    assert state.reasons[1:] == [2, 1, 0]
    assert state.levels[1:] == [0, 0, 0]


def test_propagation_after_decision_assignment():
    state = SolverState([[1, 2], [-2, 3]])
    assert propagate(state) is None
    state.new_decision_level()
    state.enqueue(-1)

    assert propagate(state) is None
    assert state.trail == [-1, 2, 3]
    assert state.reasons[1:] == [None, 0, 1]
    assert state.levels[1:] == [1, 1, 1]
    assert state.propagation_head == 3


def test_conflicting_clause_returns_its_index():
    state = SolverState([[1], [-1]])

    assert propagate(state) == 1
    assert state.trail == [1]
    assert state.reasons[1] == 0


@pytest.mark.parametrize(
    ("clauses", "conflict"),
    [
        ([], None),
        ([[]], 0),
        ([[1], []], 1),
    ],
)
def test_empty_cnf_and_empty_clause(clauses, conflict):
    state = SolverState(clauses)

    assert propagate(state) == conflict

def test_repeated_propagation_does_not_duplicate_assignments():
    state = SolverState([[1]])
    events: list[TraceEvent] = []
    assert propagate(state, trace=events.append) is None
    trail = state.trail.copy()
    reasons = state.reasons.copy()

    assert propagate(state, trace=events.append) is None
    assert state.trail == trail
    assert state.reasons == reasons
    assert state.propagation_head == len(trail)
    assert events == [TraceEvent("propagation", 0, literal=1, clause=(1,))]


def test_propagation_after_backtracking():
    state = SolverState([[1, 2]])
    state.new_decision_level()
    state.enqueue(-1)
    assert propagate(state) is None
    state.backtrack(0)
    state.new_decision_level()
    state.enqueue(-2)

    assert propagate(state) is None
    assert state.trail == [-2, 1]
    assert state.reasons[1:] == [0, None]
    assert state.levels[1:] == [1, 1]


def test_propagation_scans_clauses_added_after_a_fixed_point():
    state = SolverState([[1]], num_variables=2)
    assert propagate(state) is None
    state.clauses.append([-1, 2])

    assert propagate(state) is None
    assert state.trail == [1, 2]
    assert state.reasons[2] == 1
    assert state.propagation_head == 2
