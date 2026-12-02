"""Request and response models for the solver API."""

from typing import Literal

from pydantic import BaseModel, Field

from cdcl_solver.solver.trace import TraceEvent


class SolveRequest(BaseModel):
    gamma: list[str]
    conclusion: str = Field(min_length=1)
    heuristic: Literal["first", "vsids"] = "vsids"
    trace: bool = Field(default=False, strict=True)
    show_cnf: bool = Field(default=False, strict=True)


class SolveStatistics(BaseModel):
    decisions: int
    conflicts: int
    learned_clauses: int


class CNFEncoding(BaseModel):
    clauses: list[list[int]]
    variables: dict[int, str]
    auxiliary_definitions: dict[int, str]


class SolveResponse(BaseModel):
    status: Literal["SAT", "UNSAT"]
    entails: bool
    counterexample: dict[str, bool] | None
    statistics: SolveStatistics
    trace: list[TraceEvent] | None
    trace_variables: dict[int, str] | None = Field(
        description="Trace variable labels keyed by positive variable ID."
    )
    trace_truncated: bool
    cnf: CNFEncoding | None = None
