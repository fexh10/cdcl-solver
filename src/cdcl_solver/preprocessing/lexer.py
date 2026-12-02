"""Tokenize propositional formulas."""

from dataclasses import dataclass
import re


@dataclass(frozen=True, slots=True)
class Token:
    """A token with a normalized value and its original source text."""

    kind: str
    value: str
    position: int
    text: str


class LexerError(ValueError):
    """Raised when a formula contains an invalid character."""


_ATOM = re.compile(r"[A-Za-z][A-Za-z0-9_]*|[⊤⊥]")
_CONSTANTS = {
    "True": "True",
    "top": "True",
    "⊤": "True",
    "False": "False",
    "bot": "False",
    "⊥": "False",
}
_SINGLE_CHARACTER_TOKENS = frozenset("!&|()")
_UNICODE_OPERATORS = {"¬": "!", "∧": "&", "∨": "|", "→": "->", "↔": "<->"}


def tokenize(source: str) -> list[Token]:
    """Return tokens with zero-based positions in the source string."""
    tokens: list[Token] = []
    position = 0

    while position < len(source):
        character = source[position]
        if character.isspace():
            position += 1
            continue

        if source.startswith("<->", position):
            value = "<->"
            width = 3
        elif source.startswith("->", position):
            value = "->"
            width = 2
        elif character in _UNICODE_OPERATORS:
            value = _UNICODE_OPERATORS[character]
            width = 1
        elif character in _SINGLE_CHARACTER_TOKENS:
            value = character
            width = 1
        else:
            match = _ATOM.match(source, position)
            if match is None:
                raise LexerError(
                    f"Invalid character {character!r} at position {position}"
                )
            text = match.group()
            if text in _CONSTANTS:
                tokens.append(Token("CONSTANT", _CONSTANTS[text], position, text))
            else:
                tokens.append(Token("IDENTIFIER", text, position, text))
            position = match.end()
            continue

        tokens.append(Token(value, value, position, source[position : position + width]))
        position += width

    return tokens
