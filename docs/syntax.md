# Propositional formula syntax

Formulas use propositional variables, parentheses, and the ASCII or Unicode forms of these operators and truth constants.

| Meaning | ASCII | Unicode |
| --- | --- | --- |
| Negation | `!` | `¬` |
| Conjunction | `&` | `∧` |
| Disjunction | `\|` | `∨` |
| Implication | `->` | `→` |
| Biconditional | `<->` | `↔` |
| Always true | `True`, `top` | `⊤` |
| Always false | `False`, `bot` | `⊥` |

## Grammar

```ebnf
formula       = equivalence ;
equivalence   = implication, [ ( "<->" | "↔" ), implication ] ;
implication   = disjunction, [ ( "->" | "→" ), implication ] ;
disjunction   = conjunction, { ( "|" | "∨" ), conjunction } ;
conjunction   = unary, { ( "&" | "∧" ), unary } ;
unary         = ( "!" | "¬" ), unary | atom ;
atom          = identifier | constant | "(", formula, ")" ;
constant      = "True" | "top" | "⊤" | "False" | "bot" | "⊥" ;
identifier    = letter, { letter | digit | "_" } ;
letter        = "A"…"Z" | "a"…"z" ;
digit         = "0"…"9" ;
```

Whitespace is allowed between tokens and does not affect the meaning of a formula. An identifier starts with an ASCII letter, followed by zero or more ASCII letters, digits, or underscores. Examples include `p`, `q`, `r`, `x1`, and `my_var`.

`True`, `top`, `False`, and `bot` are case-sensitive reserved words and match only complete identifiers. For example, `TrueValue`, `topology`, `bottom`, and `true` are valid variables.

Constants are formulas on their own and can appear anywhere a variable can. For example, `top & (p ∨ ⊥)` and `True & (p | False)` are equivalent.

## Precedence and associativity

Operators are listed from highest to lowest precedence:

| Operator (ASCII / Unicode) | Associativity | Grouping example |
| --- | --- | --- |
| `!` / `¬` | Right (prefix) | `¬¬p` means `¬(¬p)` |
| `&` / `∧` | Left | `p ∧ q ∧ r` means `(p ∧ q) ∧ r` |
| `\|` / `∨` | Left | `p ∨ q ∨ r` means `(p ∨ q) ∨ r` |
| `->` / `→` | Right | `p → q → r` means `p → (q → r)` |
| `<->` / `↔` | None | `p ↔ q ↔ r` requires parentheses |

Parentheses override precedence.
`p ∨ q ∧ ¬r` groups as `p ∨ (q ∧ (¬r))`. A chain of biconditionals must be grouped explicitly, as in `(p ↔ q) ↔ r` or `p ↔ (q ↔ r)`.

ASCII and Unicode operators can be mixed in one formula. For example, `!(p & q) -> r`, `¬(p ∧ q) → r`, and `¬(p & q) → r` have the same meaning.

## JSON input format

The CLI and the web UI use the same JSON format for entailment problems.

```json
{
  "gamma": ["p → q", "p"],
  "conclusion": "q"
}
```

The `gamma` array contains propositional formula strings for the premises. The `conclusion` field is a non-empty formula string. Both ASCII and Unicode formula syntax work inside JSON strings, so `"p -> q"` and `"p → q"` are equivalent.

Use an empty `gamma` array for a problem with no premises.

```json
{
  "gamma": [],
  "conclusion": "p → p"
}
```
