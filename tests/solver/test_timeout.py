from types import SimpleNamespace

import pytest

from cdcl_solver import deadline as timing
from cdcl_solver.deadline import SolverTimeoutError, execution_deadline
from cdcl_solver.solver.cdcl import CDCLSolver
from cdcl_solver.solver.conflict_analysis import resolve_clauses
from cdcl_solver.solver.heuristics import FirstUnassignedHeuristic, VSIDSHeuristic
from cdcl_solver.solver.trace import TraceEvent


@pytest.fixture
def clock(monkeypatch):
    clock = SimpleNamespace(now=0.0, monotonic=lambda: clock.now)
    monkeypatch.setattr(timing, "time", clock)
    return clock


@pytest.fixture(params=["first", "vsids"])
def heuristic(request):
    return FirstUnassignedHeuristic() if request.param == "first" else VSIDSHeuristic(2)


def test_solve_is_unlimited_by_default(monkeypatch, heuristic):
    def unexpected_clock_read():
        pytest.fail("An unlimited solve should not read the clock")

    monkeypatch.setattr(timing, "time", SimpleNamespace(monotonic=unexpected_clock_read))
    assert CDCLSolver([[1, 2]], heuristic).solve().satisfiable is True


def test_solve_within_deadline_can_learn_and_return_unsat(clock, heuristic):
    solver = CDCLSolver([[1, 2], [1, -2], [-1, 2], [-1, -2]], heuristic, deadline=1.0)

    result = solver.solve()
    assert result.satisfiable is False
    assert result.learned_clauses > 0
    assert solver.solve() is result


def test_expired_deadline_stops_before_search(clock):
    events = []
    solver = CDCLSolver([[1]], trace=events.append, deadline=1.0)
    clock.now = 1.0

    with pytest.raises(SolverTimeoutError):
        solver.solve()

    assert events == []
    assert solver.state.trail == []


def test_timeout_interrupts_the_scan_of_a_single_clause(clock):
    class TimedValues(list):
        def __getitem__(self, variable):
            clock.now += 1
            return super().__getitem__(variable)

    events = []
    solver = CDCLSolver([list(range(1, 20))], trace=events.append, deadline=3.0)
    solver.state.values = TimedValues(solver.state.values)

    with pytest.raises(SolverTimeoutError):
        solver.solve()
    with pytest.raises(SolverTimeoutError):
        solver.solve()

    assert clock.now == 3.0
    assert events == [TraceEvent("initial_propagation", 0)]
    assert solver.state.trail == []


def test_timeout_interrupts_conflict_analysis_before_learning_a_clause(clock):
    events = []

    def trace(event):
        events.append(event.kind)
        if event.kind == "resolution":
            clock.now = 1.0

    clauses = [[1, 2], [1, -2], [-1, 2], [-1, -2]]
    solver = CDCLSolver(clauses, trace=trace, deadline=1.0)

    with pytest.raises(SolverTimeoutError):
        solver.solve()

    assert events[-1] == "resolution"
    assert solver.state.clauses == clauses


def test_timeout_interrupts_resolution_inside_a_wide_clause(clock):
    class TimedClause(list):
        def __iter__(self):
            for literal in super().__iter__():
                clock.now += 1
                yield literal

    with execution_deadline(4.0), pytest.raises(SolverTimeoutError):
        resolve_clauses(TimedClause(range(1, 20)), [-1, 21], 1)

    assert clock.now == 4.0
