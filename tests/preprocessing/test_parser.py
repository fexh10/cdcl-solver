import pytest

from cdcl_solver.preprocessing.ast import And, Formula, Iff, Implies, Not, Or, Variable
from cdcl_solver.preprocessing.lexer import LexerError
from cdcl_solver.preprocessing.parser import ParseError, parse_formula


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("p", Variable("p")),
        ("x1", Variable("x1")),
        ("my_var", Variable("my_var")),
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
    ],
)
def test_parse_formula_rejects_invalid_syntax(source: str, message: str) -> None:
    with pytest.raises(ParseError) as error:
        parse_formula(source)

    assert message in str(error.value)


def test_parse_formula_reports_invalid_characters_from_lexer() -> None:
    with pytest.raises(LexerError, match="Invalid character '@' at position 2"):
        parse_formula("p @ q")
