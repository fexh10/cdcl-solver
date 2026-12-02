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
from cdcl_solver.preprocessing.lexer import LexerError
from cdcl_solver.preprocessing.parser import ParseError, parse_formula


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("p", Variable("p")),
        ("x1", Variable("x1")),
        ("my_var", Variable("my_var")),
        ("True", Constant(True)),
        ("top", Constant(True)),
        ("⊤", Constant(True)),
        ("False", Constant(False)),
        ("bot", Constant(False)),
        ("⊥", Constant(False)),
        ("!p", Not(Variable("p"))),
        ("!!p", Not(Not(Variable("p")))),
        ("p & q", And(Variable("p"), Variable("q"))),
        ("p | q", Or(Variable("p"), Variable("q"))),
        ("p -> q", Implies(Variable("p"), Variable("q"))),
        ("p <-> q", Iff(Variable("p"), Variable("q"))),
        (
            "p<->q->r",
            Iff(Variable("p"), Implies(Variable("q"), Variable("r"))),
        ),
        ("p & q & r", And(And(Variable("p"), Variable("q")), Variable("r"))),
        ("p | q | r", Or(Or(Variable("p"), Variable("q")), Variable("r"))),
        ("p -> q -> r", Implies(Variable("p"), Implies(Variable("q"), Variable("r")))),
        (
            "!p & q | r -> x1 <-> s",
            Iff(
                Implies(
                    Or(And(Not(Variable("p")), Variable("q")), Variable("r")),
                    Variable("x1"),
                ),
                Variable("s"),
            ),
        ),
        ("p | (q & !r)", Or(Variable("p"), And(Variable("q"), Not(Variable("r"))))),
        ("(p | q) & r", And(Or(Variable("p"), Variable("q")), Variable("r"))),
        (
            "((p -> (q | !r)) & (x1 <-> (p & q)))",
            And(
                Implies(Variable("p"), Or(Variable("q"), Not(Variable("r")))),
                Iff(Variable("x1"), And(Variable("p"), Variable("q"))),
            ),
        ),
        ("p <-> (q <-> r)", Iff(Variable("p"), Iff(Variable("q"), Variable("r")))),
        ("(p <-> q) <-> r", Iff(Iff(Variable("p"), Variable("q")), Variable("r"))),
        ("\t! ( p\n-> q )  ", Not(Implies(Variable("p"), Variable("q")))),
    ],
)
def test_parse_formula_builds_expected_ast(source: str, expected: Formula) -> None:
    assert parse_formula(source) == expected


@pytest.mark.parametrize(
    ("ascii_source", "unicode_source", "expected"),
    [
        ("!p", "¬p", Not(Variable("p"))),
        ("p & q", "p ∧ q", And(Variable("p"), Variable("q"))),
        ("p | q", "p ∨ q", Or(Variable("p"), Variable("q"))),
        ("p -> q", "p → q", Implies(Variable("p"), Variable("q"))),
        ("p <-> q", "p ↔ q", Iff(Variable("p"), Variable("q"))),
        (
            "!(p & q)",
            "¬(p ∧ q)",
            Not(And(Variable("p"), Variable("q"))),
        ),
        (
            "!!(p | q)",
            "¬¬(p ∨ q)",
            Not(Not(Or(Variable("p"), Variable("q")))),
        ),
    ],
)
def test_unicode_and_ascii_build_identical_asts(
    ascii_source: str, unicode_source: str, expected: Formula
) -> None:
    assert parse_formula(ascii_source) == expected
    assert parse_formula(unicode_source) == expected


def test_mixed_operators_preserve_precedence() -> None:
    expected = Iff(
        Implies(
            Or(And(Not(Variable("p")), Variable("q")), Variable("r")),
            Variable("s"),
        ),
        Variable("t"),
    )

    assert parse_formula("¬p & q ∨ r -> s ↔ t") == expected
    assert parse_formula("!p ∧ q | r → s <-> t") == expected


def test_constants_in_compound_formulas_preserve_precedence() -> None:
    assert parse_formula("¬bot & TrueValue ∨ ⊤ -> (topology ↔ bottom)") == Implies(
        Or(And(Not(Constant(False)), Variable("TrueValue")), Constant(True)),
        Iff(Variable("topology"), Variable("bottom")),
    )


def test_mixed_implication_is_right_associative() -> None:
    assert parse_formula("p → q -> r") == Implies(
        Variable("p"), Implies(Variable("q"), Variable("r"))
    )


def test_nested_mixed_operators_and_repeated_negation() -> None:
    assert parse_formula("¬!¬(p∨q) ∧ (r → (s|t))") == And(
        Not(Not(Not(Or(Variable("p"), Variable("q"))))),
        Implies(Variable("r"), Or(Variable("s"), Variable("t"))),
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("", "Expected a variable"),
        ("  \t", "position 3"),
        ("p &", "end of input"),
        ("-> p", "found '->'"),
        ("p -> -> q", "found '->'"),
        ("p | )", "found ')'"),
        ("()", "found ')'"),
        ("(p", "Expected ')'"),
        ("(p & q", "Expected ')'"),
        ("p q", "Unexpected token 'q'"),
        ("p)", "Unexpected token ')'"),
        ("p <-> q <-> r", "Unexpected token '<->'"),
        ("p ↔ q ↔ r", "Unexpected token '↔' at position 6"),
    ],
)
def test_parse_formula_rejects_invalid_syntax(source: str, message: str) -> None:
    with pytest.raises(ParseError) as error:
        parse_formula(source)

    assert message in str(error.value)


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("p ∨ q⊤", "Unexpected token '⊤' at position 5"),
        ("p ∨ q⊥", "Unexpected token '⊥' at position 5"),
        ("p ∨ q True", "Unexpected token 'True' at position 6"),
        ("p ∨ q top", "Unexpected token 'top' at position 6"),
        ("p ∨ q False", "Unexpected token 'False' at position 6"),
        ("p ∨ q bot", "Unexpected token 'bot' at position 6"),
        ("p ∧ → q", "at position 4; found '→'"),
    ],
)
def test_parse_errors_report_original_token_text(source: str, message: str) -> None:
    with pytest.raises(ParseError) as error:
        parse_formula(source)

    assert message in str(error.value)


def test_parse_formula_reports_invalid_characters_from_lexer() -> None:
    with pytest.raises(LexerError, match="Invalid character '@' at position 2"):
        parse_formula("p @ q")

    with pytest.raises(LexerError, match="Invalid character '⊕' at position 2"):
        parse_formula("p ⊕ q")
