import pytest

from cdcl_solver.solver.heuristics import (
    BranchingHeuristic,
    FirstUnassignedHeuristic,
    VSIDSHeuristic,
)
from cdcl_solver.solver.state import SolverState


def test_first_unassigned_selects_smallest_available_variable():
    state = SolverState([], num_variables=4)
    heuristic = FirstUnassignedHeuristic()

    assert heuristic.select_literal(state) == 1
    state.enqueue(-1)
    state.enqueue(3)
    assert heuristic.select_literal(state) == 2


def test_vsids_updates_each_variable_once_per_learned_clause():
    heuristic = VSIDSHeuristic(3)

    heuristic.update_activity([3, -3, 1, 3])
    heuristic.update_activity([-3, 2])

    assert heuristic.activity == [0.0, 1.0, 1.0, 2.0]


def test_vsids_decays_activity_by_configured_factor():
    heuristic = VSIDSHeuristic(2, decay_factor=0.5)
    heuristic.update_activity([1, 2])
    heuristic.update_activity([-2])

    heuristic.decay_activity()

    assert heuristic.activity == [0.0, 0.5, 1.0]


def test_vsids_selects_highest_activity_unassigned_variable_with_stable_ties():
    state = SolverState([], num_variables=4)
    heuristic = VSIDSHeuristic(4)
    heuristic.update_activity([3])
    heuristic.update_activity([2, 4])
    heuristic.update_activity([-4])

    assert heuristic.select_literal(state) == 4
    state.enqueue(-4)
    assert heuristic.select_literal(state) == 2
    state.enqueue(2)
    assert heuristic.select_literal(state) == 3


@pytest.mark.parametrize("heuristic", [FirstUnassignedHeuristic(), VSIDSHeuristic(2)])
def test_heuristics_return_none_when_all_variables_are_assigned(heuristic):
    state = SolverState([], num_variables=2)
    state.enqueue(1)
    state.enqueue(-2)

    assert heuristic.select_literal(state) is None
