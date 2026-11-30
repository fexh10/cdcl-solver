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


def test_explicit_variable_count_cannot_omit_clause_variables():
    with pytest.raises(ValueError):
        SolverState([[3]], num_variables=2)
