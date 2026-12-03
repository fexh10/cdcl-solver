
# CDCL Solver

A propositional logic entailment checker implemented in Python, using Tseitin encoding and a Conflict-Driven Clause Learning (CDCL) SAT solver.

Given a finite set of premises $\Gamma$ and a conclusion $A$, the program determines whether $\Gamma \models A$ by checking the satisfiability of $\Gamma \cup \{\neg A\}$. If the entailment does not hold, it returns a counterexample.

The solver implements unit propagation, First-UIP conflict analysis, clause learning, non-chronological backjumping, and two branching heuristics.

The application provides both a command-line interface and a [web interface](https://cdcl-solver.vercel.app/).

## Requirements

- [uv](https://docs.astral.sh/uv/getting-started/installation/) for Python environment and dependency management.
- [Node.js and npm](https://nodejs.org/) for running the web interface locally.

## Installation

Clone the repository and install the Python project dependencies:

```bash
git clone https://github.com/fexh10/cdcl-solver.git
cd cdcl-solver
uv sync
```

To use the web interface locally, also install the frontend dependencies:

```bash
npm --prefix frontend ci
```

## Quick Start

The `examples/` directory contains several ready-to-use problems, including the following SAT and UNSAT instances:

```bash
# Satisfiable instance (counterexample exists)
uv run cdcl-solver -i examples/implication_chains.json

# Unsatisfiable instance (entailment holds)
uv run cdcl-solver -i examples/non_chronological_backjumping.json
```

To see all available options, run:

```bash
uv run cdcl-solver --help
```

## Web Interface

The web interface provides an interactive environment for solving propositional logic entailment problems. It supports:

- Dynamic premise and conclusion editing.
- Selection of branching heuristics.
- SAT/UNSAT results, counterexamples, and solver statistics.
- Tseitin CNF visualization and auxiliary variable definitions.
- CDCL execution trace visualization.
- Mathematical rendering using KaTeX.
- JSON problem import and export.
- Predefined problems from the `examples/` directory.

### Online Deployment

The application is available at [cdcl-solver.vercel.app](https://cdcl-solver.vercel.app/).

The hosted version enforces a 20-second execution timeout. If the solver exceeds this limit, the execution is interrupted without returning a SAT or UNSAT result.

For computationally expensive problems that require more time, running the application locally is recommended.

### Running Locally

Start the FastAPI backend from the repository root:

```bash
uv run uvicorn backend.main:app --reload
```

In a separate terminal, start the frontend development server from the repository root:

```bash
npm --prefix frontend run dev
```

Open [http://localhost:5173](http://localhost:5173/) in your browser.

Both the backend and frontend development servers must remain running while using the web interface.

### Execution Timeout

By default, the local web application runs without an execution timeout.

To enable a timeout locally, copy the provided `.env.example` file to `.env` in the repository root:

```bash
cp .env.example .env
```

Set `SOLVER_TIMEOUT_SECONDS` to the desired execution time limit, expressed in seconds:

```dotenv
SOLVER_TIMEOUT_SECONDS=20
```

Restart the backend after modifying the environment configuration.

If no `.env` file is present and `SOLVER_TIMEOUT_SECONDS` is not otherwise defined in the environment, no execution timeout is applied.

The command-line interface runs without an execution timeout.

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

The same JSON format is supported by both the command-line interface and the web interface.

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
uv run cdcl-solver -i examples/implication_chains.json --heuristic first
```

To trace unit propagation, decisions, conflict analysis, and backjumps, run the following command. The SAT/UNSAT result and any counterexample still go to stdout.

```bash
uv run cdcl-solver -i examples/implication_chains.json --trace
```

## Understanding the Output

The solver reduces the entailment problem to the satisfiability of $\Gamma \cup \{\neg A\}$, represented internally as a CNF instance $S$.

Two logical outcomes are possible.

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

For the `implication_chains.json` example, the output has the following structure (abbreviated):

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

The [`examples/`](examples/) directory contains several predefined problems covering different aspects of propositional logic and CDCL.

| Example | Description | Expected result |
| --- | --- | --- |
| [Modus ponens](examples/modus_ponens.json) | Basic logical entailment. | UNSAT |
| [Simple counterexample](examples/counterexample.json) | A conclusion that does not follow from the premises. | SAT |
| [Tautology](examples/tautology.json) | A logically valid formula with no premises. | UNSAT |
| [Logical constants](examples/constants.json) | Truth constants and an empty counterexample. | SAT |
| [Conflict learning](examples/conflict_learning.json) | Conflict analysis and clause learning before finding a model. | SAT |
| [Unsatisfiable premises](examples/contradiction.json) | An inconsistent set of premises. | UNSAT |
| [Implication chains](examples/implication_chains.json) | Multiple implication chains producing a counterexample. | SAT |
| [Non-chronological backjumping](examples/non_chronological_backjumping.json) | A valid entailment illustrating conflict analysis and backjumping. | UNSAT |

All example files can be used directly with the command-line interface or selected from the web interface. They can also serve as templates for creating custom problems.

## Running Tests

The project uses `pytest` for unit and integration testing.

Run the complete test suite with:

```bash
uv run pytest
```
