"""Propositional resolution for CDCL conflict analysis."""


def resolve_clauses(first: list[int], second: list[int], pivot: int) -> list[int]:
    """Resolve on a positive variable ID, retaining literals in first-seen order."""
    if type(pivot) is not int or pivot <= 0:
        raise ValueError("pivot must be a positive variable ID")

    if pivot in first and -pivot in second:
        first_pivot = pivot
    elif -pivot in first and pivot in second:
        first_pivot = -pivot
    else:
        raise ValueError(f"clauses must contain complementary literals for pivot {pivot}")

    return list(
        dict.fromkeys(
            literal
            for clause, removed in ((first, first_pivot), (second, -first_pivot))
            for literal in clause
            if literal != removed
        )
    )
