from dataclasses import FrozenInstanceError
from unittest.mock import mock_open, patch

import pytest

from cdcl_solver.preprocessing.ast import And, Iff, Implies, Not, Or, Variable
from cdcl_solver.problem import EntailmentProblem, load_problem, parse_entailment_problem


def test_load_problem_parses_json_into_entailment_problem() -> None:
    content = '{"gamma": ["p -> q", "q -> r", "p"], "conclusion": "r"}'

    with patch("builtins.open", mock_open(read_data=content)):
        problem = load_problem("problem.json")

    assert problem == EntailmentProblem(
        (
            Implies(Variable("p"), Variable("q")),
            Implies(Variable("q"), Variable("r")),
            Variable("p"),
        ),
        Variable("r"),
    )


def test_empty_premises() -> None:
    problem = parse_entailment_problem([], "p")

    assert problem == EntailmentProblem((), Variable("p"))
    assert isinstance(problem.premises, tuple)


def test_single_premise() -> None:
    problem = parse_entailment_problem(["p -> q"], "q")

    assert problem == EntailmentProblem(
        (Implies(Variable("p"), Variable("q")),), Variable("q")
    )


def test_multiple_premises_preserve_order_and_duplicates() -> None:
    problem = parse_entailment_problem(["p", "q | r", "p"], "r")

    assert problem == EntailmentProblem(
        (Variable("p"), Or(Variable("q"), Variable("r")), Variable("p")),
        Variable("r"),
    )


def test_compound_nested_formulas() -> None:
    problem = parse_entailment_problem(
        ["!(p & (q -> r))", "(p <-> q) | r"], "(p | q) & !r"
    )

    assert problem == EntailmentProblem(
        (
            Not(And(Variable("p"), Implies(Variable("q"), Variable("r")))),
            Or(Iff(Variable("p"), Variable("q")), Variable("r")),
        ),
        And(Or(Variable("p"), Variable("q")), Not(Variable("r"))),
    )


@pytest.mark.parametrize(
    ("premises", "expected_index", "invalid_source", "detail"),
    [
        (["p &", "q"], 1, "p &", "end of input"),
        (["p", "q -> -> r", "r"], 2, "q -> -> r", "position 5"),
        (["p", "q", "r $ s"], 3, "r $ s", "Invalid character"),
    ],
)
def test_invalid_premise_identifies_formula(
    premises: list[str], expected_index: int, invalid_source: str, detail: str
) -> None:
    with pytest.raises(ValueError) as error:
        parse_entailment_problem(premises, "q")

    message = str(error.value)
    assert f"Invalid premise {expected_index}" in message
    assert repr(invalid_source) in message
    assert detail in message


@pytest.mark.parametrize("conclusion", ["", "(p & q", "p @ q"])
def test_invalid_conclusion_is_identified(conclusion: str) -> None:
    with pytest.raises(ValueError) as error:
        parse_entailment_problem(["p"], conclusion)

    assert "Invalid conclusion" in str(error.value)
    assert repr(conclusion) in str(error.value)
