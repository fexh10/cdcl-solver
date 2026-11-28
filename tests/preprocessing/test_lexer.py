import pytest

from cdcl_solver.preprocessing.lexer import LexerError, Token, tokenize


def test_tokenize_all_symbols_and_identifier_positions() -> None:
    assert tokenize("  p <-> q -> x1 & !r | (my_var) ") == [
        Token("IDENTIFIER", "p", 2),
        Token("<->", "<->", 4),
        Token("IDENTIFIER", "q", 8),
        Token("->", "->", 10),
        Token("IDENTIFIER", "x1", 13),
        Token("&", "&", 16),
        Token("!", "!", 18),
        Token("IDENTIFIER", "r", 19),
        Token("|", "|", 21),
        Token("(", "(", 23),
        Token("IDENTIFIER", "my_var", 24),
        Token(")", ")", 30),
    ]


def test_tokenize_ignores_whitespace() -> None:
    assert tokenize("\t p\n&\r\nq  ") == [
        Token("IDENTIFIER", "p", 2),
        Token("&", "&", 4),
        Token("IDENTIFIER", "q", 7),
    ]
    assert tokenize(" \t\n ") == []


def test_tokenize_compound_operators_without_spaces() -> None:
    assert tokenize("p<->q->r") == [
        Token("IDENTIFIER", "p", 0),
        Token("<->", "<->", 1),
        Token("IDENTIFIER", "q", 4),
        Token("->", "->", 5),
        Token("IDENTIFIER", "r", 7),
    ]


def test_tokenize_unicode_operators_as_ascii_tokens_with_source_positions() -> None:
    assert tokenize("¬p∧q∨r→s↔t") == [
        Token("!", "!", 0),
        Token("IDENTIFIER", "p", 1),
        Token("&", "&", 2),
        Token("IDENTIFIER", "q", 3),
        Token("|", "|", 4),
        Token("IDENTIFIER", "r", 5),
        Token("->", "->", 6),
        Token("IDENTIFIER", "s", 7),
        Token("<->", "<->", 8),
        Token("IDENTIFIER", "t", 9),
    ]


@pytest.mark.parametrize(
    ("source", "character", "position"),
    [
        ("p $ q", "$", 2),
        ("p - q", "-", 2),
        ("p <- q", "<", 2),
        ("1p", "1", 0),
        ("α", "α", 0),
        ("p ⊕ q", "⊕", 2),
        ("p ⇒ q", "⇒", 2),
    ],
)
def test_tokenize_reports_invalid_character(
    source: str, character: str, position: int
) -> None:
    with pytest.raises(LexerError, match="Invalid character") as error:
        tokenize(source)

    assert repr(character) in str(error.value)
    assert f"position {position}" in str(error.value)
