import pytest

from cdcl_solver.solver.conflict_analysis import analyze_conflict, resolve_clauses
from cdcl_solver.solver.propagation import propagate
from cdcl_solver.solver.state import SolverState


@pytest.mark.parametrize(
    "first, second, pivot, expected",
    [
        ([-1, 2], [1, 3], 1, [2, 3]),
        ([1, 2], [-1, 2], 1, [2]),
        ([1], [-1], 1, []),
        ([1, 4, 4, -1], [-1, 3, 4], 1, [4, -1, 3]),
    ],
)
def test_resolve_clauses(first, second, pivot, expected):
    original_first = first.copy()
    original_second = second.copy()

    assert resolve_clauses(first, second, pivot) == expected
    assert first == original_first
    assert second == original_second


def test_analyze_conflict_learns_unit_clause():
    state = SolverState([[-1, 2], [-1, 3], [-2, -3]])
    state.new_decision_level()
    state.enqueue(1)

    conflict = propagate(state)
    assert conflict == 2
    learned_clause, backjump_level = analyze_conflict(state, conflict)

    assert set(learned_clause) == {-1}
    assert backjump_level == 0


def test_analyze_conflict_skips_an_unrelated_decision_level():
    state = SolverState([[-1, 2], [-3, 4], [-3, 6], [-2, -4, -6]], num_variables=6)
    state.new_decision_level()
    state.enqueue(1)
    assert propagate(state) is None

    state.new_decision_level()
    state.enqueue(5)
    assert propagate(state) is None

    state.new_decision_level()
    state.enqueue(3)
    conflict = propagate(state)
    assert conflict == 3
    learned_clause, backjump_level = analyze_conflict(state, conflict)

    assert set(learned_clause) == {-2, -3}
    assert backjump_level == 1
