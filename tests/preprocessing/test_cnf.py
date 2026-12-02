
from itertools import product
from collections import Counter

import pytest

from cdcl_solver.preprocessing.ast import (
    And, Constant, Iff, Implies, Not, Or, Variable,
)
from cdcl_solver.preprocessing.cnf import TseitinEncoder
from cdcl_solver.preprocessing.parser import parse_formula


p, q = Variable("p"), Variable("q")


def has_satisfying_extension(encoder, original_values):
    auxiliary_ids = sorted(encoder.auxiliary_ids)

    for bits in product((False, True), repeat=len(auxiliary_ids)):
        values = original_values | dict(zip(auxiliary_ids, bits))

        if all(
            any(values[abs(lit)] == (lit > 0) for lit in clause)
            for clause in encoder.clauses
        ):
            return True

    return False


@pytest.mark.parametrize(
    ("formula", "expected"),
    [
        (p, (False, False, True, True)),
        (Not(p), (True, True, False, False)),
        (And(p, q), (False, False, False, True)),
        (Or(p, q), (False, True, True, True)),
        (Implies(p, q), (True, True, False, True)),
        (Iff(p, q), (True, False, False, True)),
        (Not(Or(And(p, q), Not(q))), (False, True, False, False)),
    ],
)
def test_tseitin_semantics(formula, expected):
    encoder = TseitinEncoder()
    encoder.assert_formula(formula)

    for (p_value, q_value), result in zip(product((False, True), repeat=2), expected):
        original_values = {
            encoder.variable_to_id[name]: value
            for name, value in (("p", p_value), ("q", q_value))
            if name in encoder.variable_to_id
        }

        assert has_satisfying_extension(encoder, original_values) == result


@pytest.mark.parametrize(("value", "sign"), [(True, 1), (False, -1)])
def test_tseitin_encodes_constant_with_a_unit_clause(value: bool, sign: int) -> None:
    encoder = TseitinEncoder()

    constant_id = encoder.encode(Constant(value))

    assert constant_id > 0
    assert encoder.clauses == [[sign * constant_id]]
    assert encoder.auxiliary_ids == {constant_id}
    assert encoder.variable_to_id == {}
    assert encoder.id_to_variable == {}


def test_tseitin_reuses_constant_auxiliaries_across_aliases() -> None:
    encoder = TseitinEncoder()
    true_id = encoder.encode(Constant(True))
    false_id = encoder.encode(Constant(False))
    formula_id = encoder.encode(parse_formula("(top & ⊤) | (bot & ⊥)"))

    assert true_id != false_id
    assert len(encoder.auxiliary_ids) == 5
    assert [clause for clause in encoder.clauses if len(clause) == 1] == [
        [true_id],
        [-false_id],
    ]
    assert encoder.encode(Constant(True)) == true_id
    assert encoder.encode(Constant(False)) == false_id
    assert encoder.encode(parse_formula("(True & True) | (False & False)")) == formula_id


def test_tseitin_exposes_read_only_ids_for_auxiliary_formulas() -> None:
    encoder = TseitinEncoder()
    formula = parse_formula("p & ⊤")
    formula_id = encoder.encode(formula)
    constant = Constant(True)
    constant_id = encoder.encode(constant)

    subformula_ids = encoder.subformula_ids

    assert subformula_ids == {constant: constant_id, formula: formula_id}
    with pytest.raises(TypeError):
        subformula_ids[formula] = constant_id
    assert encoder.encode(formula) == formula_id


@pytest.mark.parametrize(
    ("operator", "expected_clauses"),
    [
        (Not, [
            (-3, -1),
            (3, 1),
        ]),
        (And, [
            (-3, 1),
            (-3, 2),
            (3, -1, -2),
        ]),
        (Or, [
            (3, -1),
            (3, -2),
            (-3, 1, 2),
        ]),
        (Implies, [
            (3, 1),
            (3, -2),
            (-3, -1, 2),
        ]),
        (Iff, [
            (-3, -1, 2),
            (-3, 1, -2),
            (3, -1, -2),
            (3, 1, 2),
        ]),
    ],
)
def test_tseitin_encoding(operator, expected_clauses):
    formula = operator(p) if operator is Not else operator(p, q)

    encoder = TseitinEncoder()
    encoder.assert_formula(formula)

    ids = {
        1: encoder.variable_to_id["p"],
        3: encoder.encode(formula),
    }

    if operator is not Not:
        ids[2] = encoder.variable_to_id["q"]

    def resolve(clause):
        return frozenset(
            ids[abs(lit)] if lit > 0 else -ids[abs(lit)]
            for lit in clause
        )

    expected = Counter(
        resolve(clause)
        for clause in [*expected_clauses, (3,)]
    )
    actual = Counter(frozenset(clause) for clause in encoder.clauses)

    assert actual == expected
