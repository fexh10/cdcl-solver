import pytest

from cdcl_solver.solver.state import SolverState


@pytest.mark.parametrize(
    ("clauses", "num_variables", "expected_count"),
    [
        ([[1, -3], [2]], None, 3),
        ([[-2]], 5, 5),
        ([], None, 0),
        ([[]], None, 0),
    ],
)
def test_initial_state(clauses, num_variables, expected_count):
    state = SolverState(clauses, num_variables)

    assert state.clauses is clauses
    assert state.num_variables == expected_count
    assert state.values == [None] * (expected_count + 1)
    assert state.levels == [-1] * (expected_count + 1)
    assert state.reasons == [None] * (expected_count + 1)
    assert state.trail == []
    assert state.trail_limits == []
    assert state.decision_level == 0
    assert state.propagation_head == 0


def test_enqueue_records_decisions_reasons_and_conflicts():
    state = SolverState([[1], [-2, 3]], num_variables=4)

    assert state.enqueue(1, reason=0)
    state.new_decision_level()
    assert state.enqueue(2)
    assert state.enqueue(3, reason=1)
    state.new_decision_level()
    assert state.enqueue(-4)
    assert state.enqueue(3)
    assert not state.enqueue(-3)

    assert state.values == [None, True, True, True, False]
    assert state.levels == [-1, 0, 1, 1, 2]
    assert state.reasons == [None, 0, None, 1, None]
    assert state.trail == [1, 2, 3, -4]
    assert state.trail_limits == [1, 3]
    assert state.decision_level == 2


@pytest.mark.parametrize("literal", [0, 4, -4, True, 1.0])
def test_enqueue_rejects_invalid_literals(literal):
    state = SolverState([], num_variables=3)

    with pytest.raises(ValueError):
        state.enqueue(literal)
    assert state.trail == []


def test_backtrack_restores_state_and_preserves_lower_levels():
    state = SolverState([[1], [-2, -3], [-4, 5]], num_variables=6)
    state.enqueue(1, reason=0)
    state.new_decision_level()
    state.enqueue(2)
    state.enqueue(-3, reason=1)
    state.new_decision_level()
    state.enqueue(4)
    state.enqueue(5, reason=2)
    state.new_decision_level()
    state.enqueue(-6)
    state.propagation_head = 6

    state.backtrack(3)
    assert state.trail == [1, 2, -3, 4, 5, -6]
    assert state.trail_limits == [1, 3, 5]
    assert state.decision_level == 3
    assert state.propagation_head == 6

    state.backtrack(1)

    assert state.trail == [1, 2, -3]
    assert state.trail_limits == [1]
    assert state.decision_level == 1
    assert state.propagation_head == 3
    assert state.values[4:] == [None, None, None]
    assert state.levels[4:] == [-1, -1, -1]
    assert state.reasons[4:] == [None, None, None]
    assert (state.values[3], state.levels[3], state.reasons[3]) == (False, 1, 1)

    state.backtrack(0)

    assert state.trail == [1]
    assert state.trail_limits == []
    assert state.decision_level == 0
    assert state.propagation_head == 1
    assert state.values[1:4] == [True, None, None]
    assert state.levels[1:4] == [0, -1, -1]
    assert state.reasons[1:4] == [0, None, None]


@pytest.mark.parametrize("target_level", [-1, 2, True, 0.5])
def test_backtrack_rejects_invalid_levels(target_level):
    state = SolverState([[1]])
    state.new_decision_level()
    state.enqueue(1)

    with pytest.raises(ValueError):
        state.backtrack(target_level)
    assert state.decision_level == 1
    assert state.trail == [1]
    assert state.trail_limits == [0]
