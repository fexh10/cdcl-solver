"""Reduce propositional entailment problems to SAT instances."""

from cdcl_solver.preprocessing.ast import Formula, Not
from cdcl_solver.preprocessing.cnf import TseitinEncoder
from cdcl_solver.problem import EntailmentProblem


def reduce_entailment_to_sat(problem: EntailmentProblem) -> tuple[Formula, ...]:
    """Return the premises followed by the negated conclusion."""
    return (*problem.premises, Not(problem.conclusion))


def encode_entailment(problem: EntailmentProblem) -> TseitinEncoder:
    """Encode the premises and negated conclusion in one CNF instance."""
    encoder = TseitinEncoder()
    for formula in reduce_entailment_to_sat(problem):
        encoder.assert_formula(formula)
    return encoder
