import pytest

from cdcl_solver.preprocessing.lexer import LexerError, Token, tokenize


def test_tokenize_all_symbols_and_identifier_positions() -> None:
    assert tokenize("  p <-> q -> x1 & !r | (my_var) ") == [
        Token("IDENTIFIER", "p", 2, "p"),
        Token("<->", "<->", 4, "<->"),
        Token("IDENTIFIER", "q", 8, "q"),
        Token("->", "->", 10, "->"),
        Token("IDENTIFIER", "x1", 13, "x1"),
        Token("&", "&", 16, "&"),
        Token("!", "!", 18, "!"),
        Token("IDENTIFIER", "r", 19, "r"),
        Token("|", "|", 21, "|"),
        Token("(", "(", 23, "("),
        Token("IDENTIFIER", "my_var", 24, "my_var"),
        Token(")", ")", 30, ")"),
    ]


def test_tokenize_ignores_whitespace() -> None:
    assert tokenize("\t p\n&\r\nq  ") == [
        Token("IDENTIFIER", "p", 2, "p"),
        Token("&", "&", 4, "&"),
        Token("IDENTIFIER", "q", 7, "q"),
    ]
    assert tokenize(" \t\n ") == []


def test_tokenize_compound_operators_without_spaces() -> None:
    assert tokenize("p<->q->r") == [
        Token("IDENTIFIER", "p", 0, "p"),
        Token("<->", "<->", 1, "<->"),
        Token("IDENTIFIER", "q", 4, "q"),
        Token("->", "->", 5, "->"),
        Token("IDENTIFIER", "r", 7, "r"),
    ]


def test_tokenize_unicode_operators_as_ascii_tokens_with_source_positions() -> None:
    assert tokenize("¬p∧q∨r→s↔t") == [
        Token("!", "!", 0, "¬"),
        Token("IDENTIFIER", "p", 1, "p"),
        Token("&", "&", 2, "∧"),
        Token("IDENTIFIER", "q", 3, "q"),
        Token("|", "|", 4, "∨"),
        Token("IDENTIFIER", "r", 5, "r"),
        Token("->", "->", 6, "→"),
        Token("IDENTIFIER", "s", 7, "s"),
        Token("<->", "<->", 8, "↔"),
        Token("IDENTIFIER", "t", 9, "t"),
    ]


def test_tokenize_textual_operators_as_ascii_tokens_with_source_positions() -> None:
    assert tokenize("not(p and q) or r implies s iff t") == [
        Token("!", "!", 0, "not"),
        Token("(", "(", 3, "("),
        Token("IDENTIFIER", "p", 4, "p"),
        Token("&", "&", 6, "and"),
        Token("IDENTIFIER", "q", 10, "q"),
        Token(")", ")", 11, ")"),
        Token("|", "|", 13, "or"),
        Token("IDENTIFIER", "r", 16, "r"),
        Token("->", "->", 18, "implies"),
        Token("IDENTIFIER", "s", 26, "s"),
        Token("<->", "<->", 28, "iff"),
        Token("IDENTIFIER", "t", 32, "t"),
    ]


def test_tokenize_normalizes_constant_aliases_with_source_positions() -> None:
    assert tokenize("True | top | ⊤ | False | bot | ⊥") == [
        Token("CONSTANT", "True", 0, "True"),
        Token("|", "|", 5, "|"),
        Token("CONSTANT", "True", 7, "top"),
        Token("|", "|", 11, "|"),
        Token("CONSTANT", "True", 13, "⊤"),
        Token("|", "|", 15, "|"),
        Token("CONSTANT", "False", 17, "False"),
        Token("|", "|", 23, "|"),
        Token("CONSTANT", "False", 25, "bot"),
        Token("|", "|", 29, "|"),
        Token("CONSTANT", "False", 31, "⊥"),
    ]


@pytest.mark.parametrize(
    "name",
    [
        "TrueValue", "isFalse", "topology", "bottom", "true", "false", "TOP", "BOT",
        "android", "nothing", "order", "if", "if_value", "iff_value", "implies_value",
        "AND", "NOT", "OR", "IF", "IMPLIES", "IFF", "not2",
    ],
)
def test_tokenize_preserves_identifiers_that_are_not_reserved_words(name: str) -> None:
    assert tokenize(name) == [Token("IDENTIFIER", name, 0, name)]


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
        ("p and @ q", "@", 6),
    ],
)
def test_tokenize_reports_invalid_character(
    source: str, character: str, position: int
) -> None:
    with pytest.raises(LexerError, match="Invalid character") as error:
        tokenize(source)

    assert repr(character) in str(error.value)
    assert f"position {position}" in str(error.value)
