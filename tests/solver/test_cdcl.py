from cdcl_solver.solver.cdcl import handle_conflict
from cdcl_solver.solver.propagation import propagate
from cdcl_solver.solver.state import SolverState


def test_handle_conflict_asserts_a_unit_learned_clause_at_level_zero():
    clauses = [[-1, 2], [-1, 3], [-2, -3]]
    state = SolverState(clauses)
    state.new_decision_level()
    state.enqueue(1)

    conflict = propagate(state)
    assert conflict == 2
    learned_clause, backjump_level, next_conflict = handle_conflict(state, conflict)

    assert learned_clause == [-1]
    assert state.clauses == [*clauses, learned_clause]
    assert backjump_level == state.decision_level == 0
    assert state.values[1] is False
    assert state.levels[1] == 0
    assert state.reasons[1] == len(clauses)
    assert next_conflict is None


def test_handle_conflict_backjumps_past_an_unrelated_decision_level():
    clauses = [[-1, 2], [-3, 4], [-3, 6], [-2, -4, -6]]
    state = SolverState(clauses, num_variables=6)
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
    learned_clause, backjump_level, next_conflict = handle_conflict(state, conflict)

    assert set(learned_clause) == {-2, -3}
    assert state.clauses == [*clauses, learned_clause]
    assert backjump_level == state.decision_level == 1
    assert state.trail == [1, 2, -3]
    assert state.values[1:] == [True, True, False, None, None, None]
    assert state.levels[1:] == [1, 1, 1, -1, -1, -1]
    assert state.reasons[1:] == [None, 0, len(clauses), None, None, None]
    assert next_conflict is None
