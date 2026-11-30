from unittest.mock import mock_open, patch

from cdcl_solver.cli import load_problem
from cdcl_solver.preprocessing.ast import Implies, Variable
from cdcl_solver.problem import EntailmentProblem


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
