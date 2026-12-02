import json
from unittest.mock import mock_open, patch

import pytest

from cdcl_solver.cli import main
from cdcl_solver.preprocessing.ast import (
    And,
    Constant,
    Formula,
    Iff,
    Implies,
    Not,
    Or,
    Variable,
)
from cdcl_solver.preprocessing.reduction import encode_entailment
from cdcl_solver.problem import parse_entailment_problem
from cdcl_solver.solver.cdcl import CDCLSolver


def _evaluate(formula: Formula, assignment: dict[str, bool]) -> bool:
    match formula:
        case Constant(value):
            return value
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


@pytest.mark.parametrize(
    ("premises", "conclusion", "expected_satisfiable"),
    [
        (["p -> q", "q -> r", "p"], "r", False),
        (["p"], "q", True),
    ],
)
def test_initial_propagation_pipeline(
    premises: list[str], conclusion: str, expected_satisfiable: bool
) -> None:
    problem = parse_entailment_problem(premises, conclusion)
    encoder = encode_entailment(problem)

    result = CDCLSolver(encoder.clauses).solve()

    assert result.satisfiable is expected_satisfiable
    assert result.decisions == 0


@pytest.mark.parametrize("heuristic", ["first", "vsids"])
@pytest.mark.parametrize(
    ("premises", "conclusion"),
    [
        pytest.param(["p -> q", "q -> r", "p"], "r", id="implications"),
        pytest.param([], "True", id="true-conclusion"),
        pytest.param(["False"], "⊥", id="false-premise"),
        pytest.param(["p | bot"], "p & top", id="constants-and-variable"),
    ],
)
def test_main_reports_entailment_for_unsat_cnf(
    capsys: pytest.CaptureFixture[str],
    heuristic: str,
    premises: list[str],
    conclusion: str,
) -> None:
    content = json.dumps({"gamma": premises, "conclusion": conclusion})

    with patch("builtins.open", mock_open(read_data=content)):
        assert main(["-i", "problem.json", "--heuristic", heuristic]) == 0

    captured = capsys.readouterr()
    assert captured.out.splitlines() == [f"Γ ⊨ {conclusion}", "S: UNSAT"]
    assert captured.err == ""


@pytest.mark.parametrize("heuristic", ["first", "vsids"])
@pytest.mark.parametrize(
    ("premises", "conclusion", "expected_variables"),
    [
        pytest.param(
            [
                "(ready | backup) & (enabled <-> !blocked)",
                "(enabled & (ready | backup)) -> (approved | override)",
                "override -> (ready & !blocked)",
            ],
            "approved & (ready | audit)",
            {"approved", "audit", "backup", "blocked", "enabled", "override", "ready"},
            id="nested-formulas",
        ),
        pytest.param(["top"], "bot", set(), id="constants-only"),
        pytest.param(
            ["TrueValue & ⊤", "bottom <-> False"],
            "bot | bottom",
            {"TrueValue", "bottom"},
            id="constants-and-variables",
        ),
    ],
)
def test_main_displays_valid_counterexample_with_only_original_variables(
    capsys: pytest.CaptureFixture[str],
    heuristic: str,
    premises: list[str],
    conclusion: str,
    expected_variables: set[str],
) -> None:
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
    assert set(assignment) == expected_variables

    problem = parse_entailment_problem(premises, conclusion)
    for source, formula in zip(premises, problem.premises, strict=True):
        assert _evaluate(formula, assignment), source
    assert not _evaluate(problem.conclusion, assignment)
