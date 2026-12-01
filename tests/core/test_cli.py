import json
from unittest.mock import mock_open, patch

import pytest

from cdcl_solver.cli import load_problem, main
from cdcl_solver.preprocessing.ast import And, Formula, Iff, Implies, Not, Or, Variable
from cdcl_solver.problem import EntailmentProblem, parse_entailment_problem


def _evaluate(formula: Formula, assignment: dict[str, bool]) -> bool:
    match formula:
        case Variable(name):
            return assignment[name]
        case Not(operand):
            return not _evaluate(operand, assignment)
        case And(left, right):
            return _evaluate(left, assignment) and _evaluate(right, assignment)
        case Or(left, right):
            return _evaluate(left, assignment) or _evaluate(right, assignment)
        case Implies(left, right):
            return not _evaluate(left, assignment) or _evaluate(right, assignment)
        case Iff(left, right):
            return _evaluate(left, assignment) == _evaluate(right, assignment)
        case _:
            raise AssertionError(f"Unsupported formula: {formula!r}")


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


@pytest.mark.parametrize("heuristic", ["first", "vsids"])
def test_main_reports_entailment_for_unsat_cnf(
    capsys: pytest.CaptureFixture[str], heuristic: str
) -> None:
    content = '{"gamma": ["p -> q", "q -> r", "p"], "conclusion": "r"}'

    with patch("builtins.open", mock_open(read_data=content)):
        assert main(["-i", "problem.json", "--heuristic", heuristic]) == 0

    captured = capsys.readouterr()
    assert captured.out.splitlines() == ["Γ ⊨ r", "S: UNSAT"]
    assert captured.err == ""


@pytest.mark.parametrize("heuristic", ["first", "vsids"])
def test_main_displays_valid_counterexample_for_nested_formulas(
    capsys: pytest.CaptureFixture[str], heuristic: str
) -> None:
    premises = [
        "(ready | backup) & (enabled <-> !blocked)",
        "(enabled & (ready | backup)) -> (approved | override)",
        "override -> (ready & !blocked)",
    ]
    conclusion = "approved & (ready | audit)"
    content = json.dumps({"gamma": premises, "conclusion": conclusion})

    with patch("builtins.open", mock_open(read_data=content)):
        assert main(["-i", "problem.json", "--heuristic", heuristic]) == 0

    captured = capsys.readouterr()
    lines = captured.out.splitlines()
    assert lines[:4] == [f"Γ ⊭ {conclusion}", "S: SAT", "", "Counterexample:"]
    assert captured.err == ""

    assignment: dict[str, bool] = {}
    for line in lines[4:]:
        name, value = line.strip().split(" = ")
        assert name not in assignment
        assert value in {"True", "False"}
        assignment[name] = value == "True"
    assert set(assignment) == {
        "approved",
        "audit",
        "backup",
        "blocked",
        "enabled",
        "override",
        "ready",
    }

    problem = parse_entailment_problem(premises, conclusion)
    for source, formula in zip(premises, problem.premises, strict=True):
        assert _evaluate(formula, assignment), source
    assert not _evaluate(problem.conclusion, assignment)
