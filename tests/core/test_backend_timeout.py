from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from cdcl_solver import deadline as timing
from cdcl_solver.preprocessing import lexer
from cdcl_solver.preprocessing.ast import Constant
from cdcl_solver.preprocessing.cnf import TseitinEncoder


@pytest.fixture(scope="module")
def backend():
    with pytest.MonkeyPatch.context() as paths:
        paths.syspath_prepend(Path(__file__).resolve().parents[2])
        paths.setenv("SOLVER_TIMEOUT_SECONDS", "1")
        from backend import main
    return main


@pytest.fixture
def env_file(backend, monkeypatch, tmp_path):
    path = tmp_path / ".env"
    monkeypatch.setattr(backend, "_ENV_FILE", path)
    return path


@pytest.fixture
def clock(backend, monkeypatch):
    clock = SimpleNamespace(now=0.0, monotonic=lambda: clock.now)
    monkeypatch.setattr(backend, "SOLVER_TIMEOUT_SECONDS", 1.0)
    monkeypatch.setattr(backend, "time", clock)
    monkeypatch.setattr(timing, "time", clock)
    return clock


@pytest.mark.parametrize("configured", ["", "oops", "0", "-1", "NaN", "inf", "-inf"])
def test_invalid_timeout_configuration_fails_clearly(backend, monkeypatch, configured):
    monkeypatch.setenv("SOLVER_TIMEOUT_SECONDS", configured)

    with pytest.raises(ValueError, match="SOLVER_TIMEOUT_SECONDS must be a finite positive number"):
        backend._read_solver_timeout()


def test_timeout_configuration_is_optional_and_accepts_fractional_seconds(
    backend, monkeypatch, env_file
):
    monkeypatch.delenv("SOLVER_TIMEOUT_SECONDS", raising=False)
    assert backend._read_solver_timeout() is None

    monkeypatch.setenv("SOLVER_TIMEOUT_SECONDS", "0.25")
    assert backend._read_solver_timeout() == 0.25


def test_timeout_reads_env_file_and_prefers_process_environment(backend, monkeypatch, env_file):
    env_file.write_text(
        "# Local configuration\nUNRELATED_SETTING=1\n"
        "export SOLVER_TIMEOUT_SECONDS = '0.25' # seconds\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("SOLVER_TIMEOUT_SECONDS", raising=False)
    assert backend._read_solver_timeout() == 0.25

    monkeypatch.setenv("SOLVER_TIMEOUT_SECONDS", "2")
    assert backend._read_solver_timeout() == 2.0


def test_timeout_rejects_an_invalid_value_from_env_file(backend, monkeypatch, env_file):
    env_file.write_text("SOLVER_TIMEOUT_SECONDS=nan\n", encoding="utf-8")
    monkeypatch.delenv("SOLVER_TIMEOUT_SECONDS", raising=False)

    with pytest.raises(ValueError, match="SOLVER_TIMEOUT_SECONDS must be a finite positive number"):
        backend._read_solver_timeout()


def test_request_times_out_during_tokenization_and_the_next_request_can_solve(backend, clock, monkeypatch):
    match_atom = lexer._ATOM.match
    positions = []

    def match(source, position):
        positions.append(position)
        if len(positions) == 1:
            clock.now = 1.0
        return match_atom(source, position)

    monkeypatch.setattr(lexer, "_ATOM", SimpleNamespace(match=match))
    request = backend.SolveRequest(gamma=["p and q"], conclusion="p", show_cnf=True, trace=True)

    with pytest.raises(HTTPException) as error:
        backend.solve(request)

    assert positions == [0]
    assert error.value.status_code == 504
    assert error.value.detail == {
        "code": "SOLVER_TIMEOUT",
        "message": "The solver exceeded the execution time limit.",
    }

    result = backend.solve(request)
    assert result.status == "UNSAT"
    assert result.cnf is not None
    assert result.trace is not None and result.trace[-1].kind == "outcome"


def test_request_times_out_during_tseitin_encoding(backend, clock, monkeypatch):
    new_auxiliary = TseitinEncoder._new_auxiliary
    encoded = []

    def allocate(self, formula):
        variable = new_auxiliary(self, formula)
        encoded.append(formula)
        clock.now = 1.0
        return variable

    monkeypatch.setattr(TseitinEncoder, "_new_auxiliary", allocate)

    with pytest.raises(HTTPException) as error:
        backend.solve(backend.SolveRequest(gamma=["top and p"], conclusion="p"))

    assert error.value.status_code == 504
    assert error.value.detail["code"] == "SOLVER_TIMEOUT"
    assert encoded == [Constant(True)]
