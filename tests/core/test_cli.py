from unittest.mock import mock_open, patch

import pytest

from cdcl_solver.cli import load_problem, main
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


def test_main_reports_entailment_for_unsat_cnf(capsys: pytest.CaptureFixture[str]) -> None:
    content = '{"gamma": ["p -> q", "q -> r", "p"], "conclusion": "r"}'

    with patch("builtins.open", mock_open(read_data=content)):
        assert main(["-i", "problem.json"]) == 0

    captured = capsys.readouterr()
    assert captured.out.splitlines() == ["Γ ⊨ r", "S: UNSAT"]
    assert captured.err == ""


def test_main_displays_counterexample_for_sat_cnf(capsys: pytest.CaptureFixture[str]) -> None:
    content = '{"gamma": ["p -> q"], "conclusion": "p"}'

    with patch("builtins.open", mock_open(read_data=content)):
        assert main(["-i", "problem.json", "--heuristic", "first"]) == 0

    captured = capsys.readouterr()
    lines = captured.out.splitlines()
    assert lines[:4] == ["Γ ⊭ p", "S: SAT", "", "Counterexample:"]
    assert len(lines) == 6
    counterexample = dict(line.strip().split(" = ") for line in lines[4:])
    assert list(counterexample) == ["p", "q"]
    assert set(counterexample.values()) <= {"True", "False"}
    p = counterexample["p"] == "True"
    q = counterexample["q"] == "True"
    assert (not p) or q
    assert not p
    assert captured.err == ""
