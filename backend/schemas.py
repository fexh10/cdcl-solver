"""Request and response models for the solver API."""

from typing import Literal

from pydantic import BaseModel, Field


class SolveRequest(BaseModel):
    gamma: list[str]
    conclusion: str = Field(min_length=1)
    heuristic: Literal["first", "vsids"] = "vsids"


class SolveStatistics(BaseModel):
    decisions: int
    conflicts: int
    learned_clauses: int


class SolveResponse(BaseModel):
    status: Literal["SAT", "UNSAT"]
    entails: bool
    counterexample: dict[str, bool] | None
    statistics: SolveStatistics
