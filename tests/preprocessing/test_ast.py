from dataclasses import FrozenInstanceError

import pytest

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


def test_constants_are_formula_nodes_with_distinct_truth_values() -> None:
    constant = Constant(True)

    assert isinstance(constant, Formula)
    assert constant.value is True
    assert constant == Constant(True)
    assert constant != Constant(False)


def test_variable_and_negation_are_formula_nodes() -> None:
    variable = Variable("x1")
    formula = Not(Not(variable))

    assert isinstance(variable, Formula)
    assert isinstance(formula, Formula)
    assert formula == Not(Not(Variable("x1")))
    assert repr(formula) == (
        "Not(operand=Not(operand=Variable(name='x1')))"
    )


def test_binary_nodes_preserve_operand_order_and_nesting() -> None:
    p, q, r = Variable("p"), Variable("q"), Variable("r")

    assert And(And(p, q), r) != And(p, And(q, r))
    assert Or(p, And(q, Not(r))) == Or(
        Variable("p"), And(Variable("q"), Not(Variable("r")))
    )
    assert Implies(p, Implies(q, r)).right == Implies(q, r)
    assert Iff(p, q) == Iff(Variable("p"), Variable("q"))
    assert And(p, q) != Or(p, q)


@pytest.mark.parametrize(
    ("node", "expected"),
    [
        (
            And(Variable("p"), Variable("q")),
            "And(left=Variable(name='p'), right=Variable(name='q'))",
        ),
        (
            Or(Variable("p"), Variable("q")),
            "Or(left=Variable(name='p'), right=Variable(name='q'))",
        ),
        (
            Implies(Variable("p"), Variable("q")),
            "Implies(left=Variable(name='p'), right=Variable(name='q'))",
        ),
        (
            Iff(Variable("p"), Variable("q")),
            "Iff(left=Variable(name='p'), right=Variable(name='q'))",
        ),
    ],
)
def test_binary_node_repr(node: Formula, expected: str) -> None:
    assert repr(node) == expected


@pytest.mark.parametrize(
    ("node", "field", "replacement"),
    [
        (Constant(True), "value", False),
        (Variable("p"), "name", "q"),
        (Not(Variable("p")), "operand", Variable("q")),
        (And(Variable("p"), Variable("q")), "left", Variable("r")),
        (Or(Variable("p"), Variable("q")), "right", Variable("r")),
        (Implies(Variable("p"), Variable("q")), "right", Variable("r")),
        (Iff(Variable("p"), Variable("q")), "left", Variable("r")),
    ],
)
def test_nodes_are_immutable(node: Formula, field: str, replacement: object) -> None:
    with pytest.raises(FrozenInstanceError):
        setattr(node, field, replacement)


def test_equal_trees_have_equal_hashes() -> None:
    first = Implies(And(Variable("p"), Variable("q")), Not(Variable("r")))
    second = Implies(And(Variable("p"), Variable("q")), Not(Variable("r")))

    assert first == second
    assert hash(first) == hash(second)
    assert len({first, second}) == 1
