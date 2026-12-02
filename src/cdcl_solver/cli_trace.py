"""Format CDCL trace events for the command line."""

from collections.abc import Mapping

from cdcl_solver.solver.trace import TraceEvent


def _variable_name(variable: int, names: Mapping[int, str]) -> str:
    name = names.get(variable)
    return name if name is not None else f"τ{variable}"


def _assignment(literal: int, names: Mapping[int, str]) -> str:
    return f"{_variable_name(abs(literal), names)} = {literal > 0}"


def _clause(literals: tuple[int, ...], names: Mapping[int, str]) -> str:
    body = ", ".join(
        ("¬" if literal < 0 else "") + _variable_name(abs(literal), names)
        for literal in literals
    )
    return f"{{{body}}}"


def format_trace_event(event: TraceEvent, names: Mapping[int, str]) -> str:
    """Render one event using names from the original propositional formulas."""
    level = event.level
    match event:
        case TraceEvent("initial_propagation"):
            message = "Initial unit propagation"
        case TraceEvent("decision_level"):
            message = "New decision level"
        case TraceEvent("decision", literal=int(literal)):
            message = f"Decide {_assignment(literal, names)}"
        case TraceEvent("propagation", literal=int(literal)):
            message = f"Propagate {_assignment(literal, names)} from {_clause(event.clause, names)}"
        case TraceEvent("conflict"):
            message = f"Conflict in {_clause(event.clause, names)}"
        case TraceEvent("resolution", pivot=int(pivot)):
            message = (
                f"Resolve on {_variable_name(pivot, names)} "
                f"to obtain {_clause(event.clause, names)}"
            )
        case TraceEvent("first_uip", literal=int(literal)):
            message = f"First-UIP is {_assignment(literal, names)}"
        case TraceEvent("learned_clause"):
            message = f"Learned clause {_clause(event.clause, names)}"
        case TraceEvent("backjump", target_level=int(target_level)):
            message = f"Backjump from level {level} to level {target_level}"
            level = target_level
        case TraceEvent("asserting", literal=int(literal)):
            message = f"Assert {_assignment(literal, names)} from {_clause(event.clause, names)}"
        case TraceEvent("outcome", satisfiable=bool(satisfiable)):
            message = "Result is SAT" if satisfiable else "Result is UNSAT"
        case _:
            raise ValueError(f"Invalid trace event: {event!r}")
    return f"[Level {level}] {message}"
