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


_IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
_SINGLE_CHARACTER_TOKENS = frozenset("!&|()")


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
        elif source.startswith("->", position):
            value = "->"
        elif character in _SINGLE_CHARACTER_TOKENS:
            value = character
        else:
            match = _IDENTIFIER.match(source, position)
            if match is None:
                raise LexerError(
                    f"Invalid character {character!r} at position {position}"
                )
            value = match.group()
            tokens.append(Token("IDENTIFIER", value, position))
            position = match.end()
            continue

        tokens.append(Token(value, value, position))
        position += len(value)

    return tokens
