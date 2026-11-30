import pytest

from cdcl_solver.cli import run_initial_propagation
from cdcl_solver.problem import parse_entailment_problem


@pytest.mark.parametrize(
    ("premises", "conclusion", "expect_conflict"),
    [
        (["p -> q", "q -> r", "p"], "r", True),
        (["p"], "q", False),
    ],
)
def test_initial_propagation_pipeline(premises: list[str], conclusion: str, expect_conflict: bool) -> None:
    problem = parse_entailment_problem(premises, conclusion)

    state, conflict = run_initial_propagation(problem)

    assert state.decision_level == 0
    if expect_conflict:
        assert isinstance(conflict, int)
        assert 0 <= conflict < len(state.clauses)
    else:
        assert conflict is None
