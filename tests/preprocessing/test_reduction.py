from itertools import product

from cdcl_solver.preprocessing.ast import And, Iff, Implies, Not, Or, Variable
from cdcl_solver.preprocessing.reduction import (
    encode_entailment,
    reduce_entailment_to_sat,
)
from cdcl_solver.problem import EntailmentProblem


def test_empty_premises() -> None:
    p = Variable("p")

    assert reduce_entailment_to_sat(EntailmentProblem((), p)) == (Not(p),)


def test_single_premise_and_negated_conclusion_preserve_input() -> None:
    p, q = Variable("p"), Variable("q")
    premise = Implies(p, q)
    conclusion = Not(q)
    problem = EntailmentProblem((premise,), conclusion)

    result = reduce_entailment_to_sat(problem)

    assert result == (premise, Not(Not(q)))
    assert result[0] is premise
    assert result[1].operand is conclusion
    assert problem.premises == (premise,)
    assert problem.conclusion is conclusion


def test_multiple_premises_preserve_order_and_duplicates() -> None:
    p, q, r = Variable("p"), Variable("q"), Variable("r")
    p_implies_q = Implies(p, q)
    q_implies_r = Implies(q, r)
    problem = EntailmentProblem((p_implies_q, q_implies_r, p), r)

    assert reduce_entailment_to_sat(problem) == (
        p_implies_q,
        q_implies_r,
        p,
        Not(r),
    )
    assert reduce_entailment_to_sat(
        EntailmentProblem((*problem.premises, p), r)
    ) == (p_implies_q, q_implies_r, p, p, Not(r))


def test_encode_entailment_with_empty_premises() -> None:
    encoder = encode_entailment(EntailmentProblem((), Variable("p")))

    assert encoder.variable_to_id == {"p": 1}
    assert encoder.id_to_variable == {1: "p"}
    assert encoder.auxiliary_ids == {2}
    assert encoder.clauses == [[-2, -1], [2, 1], [2]]


def test_encode_entailment_reuses_repeated_premise() -> None:
    p, q = Variable("p"), Variable("q")
    premise = Implies(p, q)
    encoder = encode_entailment(EntailmentProblem((premise, premise), q))

    assert encoder.variable_to_id == {"p": 1, "q": 2}
    assert len(encoder.auxiliary_ids) == 2
    assert len(encoder.clauses) == 8
    assert encoder.clauses.count([encoder.encode(premise)]) == 2
