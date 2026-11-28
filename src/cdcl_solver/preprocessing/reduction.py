"""Reduce propositional entailment problems to SAT instances."""

from cdcl_solver.preprocessing.ast import Formula, Not
from cdcl_solver.problem import EntailmentProblem


def reduce_entailment_to_sat(problem: EntailmentProblem) -> tuple[Formula, ...]:
    """Return the premises followed by the negated conclusion."""
    return (*problem.premises, Not(problem.conclusion))
