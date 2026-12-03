"""Tseitin encoding of propositional formulas as integer CNF clauses."""

from collections.abc import Mapping
from types import MappingProxyType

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


class TseitinEncoder:
    """Build CNF incrementally with shared IDs and clauses across formulas.

    Attributes:
        clauses (list[list[int]]): list of clauses, each containing signed integer literals.
        variable_to_id (dict[str, int]): maps variable names to their IDs.
        id_to_variable (dict[int, str]): maps IDs to variable names.
        auxiliary_ids (set[int]): set of IDs assigned to constants and compound subformulas.
    IDs are positive and unique across both kinds of variables.
    """

    def __init__(self) -> None:
        self.clauses: list[list[int]] = []
        self.variable_to_id: dict[str, int] = {}
        self.id_to_variable: dict[int, str] = {}
        self.auxiliary_ids: set[int] = set()
        self._subformula_ids: dict[Formula, int] = {}
        self._next_id = 1

    @property
    def subformula_ids(self) -> Mapping[Formula, int]:
        """Return a read-only view of the auxiliary IDs assigned to subformulas."""
        return MappingProxyType(self._subformula_ids)

    def encode(self, formula: Formula) -> int:
        """Return the positive literal equivalent to ``formula``."""
        check_deadline()
        if isinstance(formula, Variable):
            if formula.name not in self.variable_to_id:
                variable_id = self._next_id
                self._next_id += 1
                self.variable_to_id[formula.name] = variable_id
                self.id_to_variable[variable_id] = formula.name
            return self.variable_to_id[formula.name]

        if formula in self._subformula_ids:
            return self._subformula_ids[formula]

        if isinstance(formula, Constant):
            result = self._new_auxiliary(formula)
            self.clauses.append([result if formula.value else -result])
        elif isinstance(formula, Not):
            operand = self.encode(formula.operand)
            result = self._new_auxiliary(formula)
            self.clauses.extend([[-result, -operand], [result, operand]])
        elif isinstance(formula, (And, Or, Implies, Iff)):
            left = self.encode(formula.left)
            right = self.encode(formula.right)
            result = self._new_auxiliary(formula)

            if isinstance(formula, And):
                self.clauses.extend(
                    [[-result, left], [-result, right], [result, -left, -right]]
                )
            elif isinstance(formula, Or):
                self.clauses.extend(
                    [[result, -left], [result, -right], [-result, left, right]]
                )
            elif isinstance(formula, Implies):
                self.clauses.extend(
                    [[result, left], [result, -right], [-result, -left, right]]
                )
            else:
                self.clauses.extend(
                    [
                        [-result, -left, right],
                        [-result, left, -right],
                        [result, -left, -right],
                        [result, left, right],
                    ]
                )
        else:
            raise TypeError(f"Unsupported formula type: {type(formula).__name__}")

        return result

    def assert_formula(self, formula: Formula) -> None:
        """Add a unit clause requiring ``formula`` to be true."""
        self.clauses.append([self.encode(formula)])

    def _new_auxiliary(self, formula: Formula) -> int:
        auxiliary_id = self._next_id
        self._next_id += 1
        self.auxiliary_ids.add(auxiliary_id)
        self._subformula_ids[formula] = auxiliary_id
        return auxiliary_id
