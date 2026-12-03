
# CDCL Solver

A propositional logic entailment checker implemented in Python, using Tseitin encoding and a Conflict-Driven Clause Learning (CDCL) SAT solver.

Given a finite set of premises $\Gamma$ and a conclusion $A$, the program determines whether $\Gamma \models A$ by checking the satisfiability of $\Gamma \cup \{\neg A\}$. If the entailment does not hold, it returns a counterexample.

The solver implements unit propagation, First-UIP conflict analysis, clause learning, non-chronological backjumping, and two branching heuristics.

## Requirements

- [uv](https://docs.astral.sh/uv/getting-started/installation/) for Python environment and dependency management.

## Installation

Clone the repository and install the project dependencies:

```bash
git clone https://github.com/fexh10/cdcl-solver.git
cd cdcl-solver
uv sync
```

## Quick Start

The `examples/` directory contains two ready-to-use problems:

```bash
# Satisfiable instance (counterexample exists)
uv run cdcl-solver -i examples/sat.json

# Unsatisfiable instance (entailment holds)
uv run cdcl-solver -i examples/unsat.json
```

To see all available options, run:

```bash
uv run cdcl-solver --help
```

## Input Format

The program accepts a JSON file containing two required fields:

- `gamma`: an array of propositional formulas representing the premises.
- `conclusion`: a single propositional formula to be checked.

For example:

```json
{
  "gamma": ["p implies q", "q → r", "p"],
  "conclusion": "r"
}
```

Each formula must be provided as a string. An empty `gamma` array is also supported.

### Formula Syntax

Logical operators support ASCII symbols, Unicode symbols, and lowercase keywords.

| Meaning | ASCII symbol | Unicode symbol | Textual form |
| --- | --- | --- | --- |
| Negation | `!` | `¬` | `not` |
| Conjunction | `&` | `∧` | `and` |
| Disjunction | `\|` | `∨` | `or` |
| Implication | `->` | `→` | `implies` |
| Biconditional | `<->` | `↔` | `iff` |
| Always true | — | `⊤` | `True`, `top` |
| Always false | — | `⊥` | `False`, `bot` |

You can mix these forms within a formula, as in `not (p ∧ q) -> r`. Operator keywords and textual truth constants are case-sensitive and reserved only as whole words. For example, `if`, `implies_value`, and `AND` are valid variable names.

From highest to lowest, operator precedence is negation, conjunction, disjunction, implication, and biconditional. Parentheses override precedence. Implication is infix and groups to the right, so `p implies q implies r` means `p implies (q implies r)`.

For the complete grammar, associativity rules, and additional examples, see the [Formula Syntax Guide](docs/syntax.md).

## Command-Line Options

| Option | Description |
| --- | --- |
| `-i`, `--input` | Path to the input JSON file (required). |
| `-H`, `--heuristic` | Branching heuristic: `vsids` (default) or `first`. |
| `-t`, `--trace` | Write the CDCL execution trace to stderr. |
| `-h`, `--help` | Display the help message. |

The default branching heuristic is a simplified VSIDS implementation, which selects variables based on their activity during conflict analysis. Alternatively, the first-unassigned heuristic selects the first available variable.

To use the latter:

```bash
uv run cdcl-solver -i examples/sat.json --heuristic first
```

To trace unit propagation, decisions, conflict analysis, and backjumps, run the following command. The SAT/UNSAT result and any counterexample still go to stdout.

```bash
uv run cdcl-solver -i examples/sat.json --trace
```

## Understanding the Output

The solver reduces the entailment problem to the satisfiability of $\Gamma \cup \{\neg A\}$, represented internally as a CNF instance $S$.

Two outcomes are possible.

### UNSAT: Entailment Holds

If $S$ is unsatisfiable, no truth assignment can satisfy all premises while falsifying the conclusion. Therefore, $\Gamma \models A$.

For example, given the input:

```json
{
  "gamma": ["p -> q", "q -> r", "p"],
  "conclusion": "r"
}
```

The output is:

```text
Γ ⊨ r
S: UNSAT
```

Since every assignment satisfying $\Gamma$ also satisfies $A$, the conclusion is a logical consequence of the premises.

### SAT: Entailment Does Not Hold

If $S$ is satisfiable, there exists a truth assignment that satisfies every premise in $\Gamma$ while making $A$ false. Therefore, $\Gamma \not\models A$.

The program returns a counterexample showing the truth values assigned to the original propositional variables.

For the provided SAT example, the output has the following structure (abbreviated):

```text
Γ ⊭ v
S: SAT

Counterexample:
  a = True
  b = True
  ...
  p = False
  q = True
  ...
  v = False
  ...
```

The exact assignment may vary depending on the branching heuristic. However, every valid counterexample satisfies all premises while falsifying the conclusion.

Auxiliary variables introduced during Tseitin encoding are excluded from the output.

## Examples

The repository includes two example inputs:

- [SAT example](examples/sat.json): demonstrates a case where the conclusion does not follow from the premises, producing a counterexample.
- [UNSAT example](examples/unsat.json): demonstrates a valid logical consequence.

These files can also be used as templates for creating custom problems.

## Running Tests

The project uses `pytest` for unit and integration testing.

Run the complete test suite with:

```bash
uv run pytest
```
