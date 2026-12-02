"""Tokenize propositional formulas."""

from dataclasses import dataclass
import re


@dataclass(frozen=True, slots=True)
class Token:
    kind: str
    value: str
    position: int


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
            value = match.group()
            if value in _CONSTANTS:
                tokens.append(Token("CONSTANT", _CONSTANTS[value], position))
            else:
                tokens.append(Token("IDENTIFIER", value, position))
            position = match.end()
            continue

        tokens.append(Token(value, value, position))
        position += width

    return tokens
