import pytest

from cdcl_solver.preprocessing.formatting import format_formula
from cdcl_solver.preprocessing.parser import parse_formula


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("my_var", "my_var"),
        ("top", "⊤"),
        ("bot", "⊥"),
        ("!!p", "¬¬p"),
        ("p & q", "p ∧ q"),
        ("p | q", "p ∨ q"),
        ("p -> q", "p → q"),
        ("p <-> q", "p ↔ q"),
        ("!(p & (q | bot))", "¬(p ∧ (q ∨ ⊥))"),
        ("p & q & r", "(p ∧ q) ∧ r"),
        ("p & (q & r)", "p ∧ (q ∧ r)"),
        ("p -> q -> r", "p → (q → r)"),
        ("(p -> q) -> r", "(p → q) → r"),
        ("p <-> (q <-> r)", "p ↔ (q ↔ r)"),
        ("(p <-> q) <-> r", "(p ↔ q) ↔ r"),
    ],
)
def test_format_formula_preserves_the_syntax_tree(source: str, expected: str) -> None:
    formula = parse_formula(source)

    rendered = format_formula(formula)

    assert rendered == expected
    assert parse_formula(rendered) == formula
