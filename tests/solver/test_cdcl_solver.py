from copy import deepcopy

import pytest

from cdcl_solver.solver.cdcl import CDCLSolver
from cdcl_solver.solver.conflict_analysis import analyze_conflict
from cdcl_solver.solver.heuristics import (
    BranchingHeuristic,
    FirstUnassignedHeuristic,
    VSIDSHeuristic,
)
from cdcl_solver.solver.propagation import propagate
from cdcl_solver.solver.state import SolverState
from cdcl_solver.solver.trace import TraceEvent


BRANCHING_UNSAT = [[1, 2], [1, -2], [-1, 2], [-1, -2]]

CLAUSES = [
    [-2, 3],
    [-4, 5],
    [-5, 6],
    [-5, -1, 7],
    [-6, -7, -1],
    [-1, 5, 6],
    [-1, 5, 7],
    [1, 5],
    [1, -5],
]


@pytest.fixture(
    params=[
        pytest.param(FirstUnassignedHeuristic(), id="first"),
        pytest.param(VSIDSHeuristic(7), id="vsids"),
    ],
)
def heuristic(request) -> BranchingHeuristic:
    # Keep mutable heuristic state isolated between test cases.
    return deepcopy(request.param)


@pytest.mark.parametrize(
    "clauses, expected_satisfiable",
    [
        pytest.param([], True, id="empty-cnf"),
        pytest.param([[]], False, id="empty-clause"),
        pytest.param([[1]], True, id="unit"),
        pytest.param([[1], [-1]], False, id="contradictory-units"),
        pytest.param([[1], [-1, 2], [-2, 3]], True, id="propagation-chain"),
        pytest.param([[1], [-1, 2], [-2]], False, id="contradictory-chain"),
        pytest.param([[1, 2], [-1, 3], [-2, 3], [-3, 4]], True, id="branching-sat"),
        pytest.param(BRANCHING_UNSAT, False, id="branching-unsat"),
        pytest.param([[-1, 2], [-3, 4], [-3, 6], [-2, -4, -6]], True, id="sat-after-conflict"),
    ],
)
def test_solve(clauses, expected_satisfiable, heuristic):
    traced_heuristic = deepcopy(heuristic)
    solver = CDCLSolver(clauses, heuristic)
    result = solver.solve()
    events: list[TraceEvent] = []
    traced_result = CDCLSolver(clauses, traced_heuristic, trace=events.append).solve()

    assert traced_result == result
    assert events[0] == TraceEvent("initial_propagation", 0)
    assert events[-1].kind == "outcome"
    assert events[-1].satisfiable is expected_satisfiable
    assert result.satisfiable is expected_satisfiable
    if expected_satisfiable:
        assert result.assignment is not None
        assert set(result.assignment) == set(range(1, solver.state.num_variables + 1))
        assert all(
            any(result.assignment[abs(literal)] == (literal > 0) for literal in clause)
            for clause in clauses
        )
    else:
        assert result.assignment is None


def test_trace_records_conflict_analysis_and_backjump_in_order(heuristic):
    clauses = [[-1, 2], [-4, 5], [-4, 6], [-2, -5, -6], [4, 3], [7]]
    events: list[TraceEvent] = []
    solver = CDCLSolver(clauses, heuristic, trace=events.append)

    result = solver.solve()
    assert solver.solve() is result

    assert events == [
        TraceEvent("initial_propagation", 0),
        TraceEvent("propagation", 0, literal=7, clause=(7,)),
        TraceEvent("decision_level", 1),
        TraceEvent("decision", 1, literal=1),
        TraceEvent("propagation", 1, literal=2, clause=(-1, 2)),
        TraceEvent("decision_level", 2),
        TraceEvent("decision", 2, literal=3),
        TraceEvent("decision_level", 3),
        TraceEvent("decision", 3, literal=4),
        TraceEvent("propagation", 3, literal=5, clause=(-4, 5)),
        TraceEvent("propagation", 3, literal=6, clause=(-4, 6)),
        TraceEvent("conflict", 3, clause=(-2, -5, -6)),
        TraceEvent("resolution", 3, clause=(-2, -5, -4), pivot=6),
        TraceEvent("resolution", 3, clause=(-2, -4), pivot=5),
        TraceEvent("first_uip", 3, literal=4),
        TraceEvent("learned_clause", 3, clause=(-2, -4)),
        TraceEvent("backjump", 3, target_level=1),
        TraceEvent("asserting", 1, literal=-4, clause=(-2, -4)),
        TraceEvent("propagation", 1, literal=3, clause=(4, 3)),
        TraceEvent("decision_level", 2),
        TraceEvent("decision", 2, literal=5),
        TraceEvent("propagation", 2, literal=-6, clause=(-2, -5, -6)),
        TraceEvent("outcome", 2, satisfiable=True),
    ]


def test_solve_learns_clauses_and_updates_vsids():
    heuristic = VSIDSHeuristic(2)
    solver = CDCLSolver(BRANCHING_UNSAT, heuristic)
    result = solver.solve()

    assert result.satisfiable is False
    assert result.decisions > 0
    assert result.conflicts > 0
    assert result.learned_clauses > 0
    assert max(heuristic.activity) > 0


def test_solve_completes_the_model_without_assigning_unused_variables():
    solver = CDCLSolver([[3]])
    result = solver.solve()

    assert isinstance(solver.heuristic, VSIDSHeuristic)
    assert result.satisfiable is True
    assert result.assignment is not None
    assert set(result.assignment) == {1, 2, 3}
    assert result.assignment[3] is True
    assert all(type(value) is bool for value in result.assignment.values())
    assert solver.state.values[1:3] == [None, None]
    assert result.decisions == 0


def test_solve_rejects_an_assigned_decision_variable():
    class AssignedVariableHeuristic(BranchingHeuristic):
        def select_literal(self, state: SolverState) -> int:
            return -1

    solver = CDCLSolver([[1], [2, 3]], AssignedVariableHeuristic())

    with pytest.raises(ValueError, match="selected assigned variable 1"):
        solver.solve()
    assert solver.state.decision_level == 0


def test_solve_unsat_with_multiple_conflicts(heuristic):
    result = CDCLSolver(CLAUSES, heuristic).solve()

    assert result.satisfiable is False
    assert result.conflicts >= 2
    assert result.learned_clauses >= 1


def test_first_uip_computes_backjump_level():
    state = SolverState(CLAUSES)
    assert propagate(state) is None
    assert not state.trail

    state.new_decision_level()
    state.enqueue(1)
    assert propagate(state) is None
    assert len(state.trail) == 1

    state.new_decision_level()
    state.enqueue(2)
    assert propagate(state) is None
    assert state.values[3] is True
    assert state.reasons[3] == 0

    state.new_decision_level()
    state.enqueue(4)
    conflict = propagate(state)
    assert conflict == 4
    assert state.values[5:] == [True, True, True]
    assert state.reasons[5:] == [1, 2, 3]

    learned_clause, backjump_level = analyze_conflict(state, conflict)
    assert set(learned_clause) == {-1, -5}
    assert backjump_level == 1
