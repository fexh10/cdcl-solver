"""Parse propositional formulas into syntax trees."""

from cdcl_solver.deadline import check_deadline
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
from cdcl_solver.preprocessing.lexer import Token, tokenize


class ParseError(ValueError):
    """Raised when a formula does not follow the documented grammar."""


class _Parser:
    def __init__(self, tokens: list[Token], source_length: int) -> None:
        self._tokens = tokens
        self._source_length = source_length
        self._index = 0

    def parse(self) -> Formula:
        formula = self._parse_equivalence()
        token = self._current()
        if token is not None:
            raise ParseError(
                f"Unexpected token {token.text!r} at position {token.position}"
            )
        return formula

    def _current(self) -> Token | None:
        check_deadline()
        if self._index < len(self._tokens):
            return self._tokens[self._index]
        return None

    def _accept(self, kind: str) -> bool:
        token = self._current()
        if token is not None and token.kind == kind:
            self._index += 1
            return True
        return False

    def _parse_equivalence(self) -> Formula:
        left = self._parse_implication()
        if self._accept("<->"):
            return Iff(left, self._parse_implication())
        return left

    def _parse_implication(self) -> Formula:
        left = self._parse_disjunction()
        if self._accept("->"):
            return Implies(left, self._parse_implication())
        return left

    def _parse_disjunction(self) -> Formula:
        left = self._parse_conjunction()
        while self._accept("|"):
            left = Or(left, self._parse_conjunction())
        return left

    def _parse_conjunction(self) -> Formula:
        left = self._parse_unary()
        while self._accept("&"):
            left = And(left, self._parse_unary())
        return left

    def _parse_unary(self) -> Formula:
        if self._accept("!"):
            return Not(self._parse_unary())
        return self._parse_atom()

    def _parse_atom(self) -> Formula:
        token = self._current()
        if token is not None and token.kind in {"IDENTIFIER", "CONSTANT"}:
            self._index += 1
            if token.kind == "CONSTANT":
                return Constant(token.value == "True")
            return Variable(token.value)

        if self._accept("("):
            formula = self._parse_equivalence()
            if not self._accept(")"):
                token = self._current()
                position = token.position if token is not None else self._source_length
                raise ParseError(f"Expected ')' at position {position}")
            return formula

        position = token.position if token is not None else self._source_length
        found = repr(token.text) if token is not None else "end of input"
        raise ParseError(
            f"Expected a variable, a constant, '!', or '(' at position {position}; "
            f"found {found}"
        )


def parse_formula(source: str) -> Formula:
    """Parse a propositional formula according to the grammar."""
    return _Parser(tokenize(source), len(source)).parse()
