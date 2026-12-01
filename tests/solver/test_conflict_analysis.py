import pytest

from cdcl_solver.solver.conflict_analysis import resolve_clauses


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
