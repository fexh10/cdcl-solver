# Propositional formula syntax

Formulas use propositional variables, parentheses, and these interchangeable ASCII and Unicode operators:

| Meaning | ASCII | Unicode |
| --- | --- | --- |
| Negation | `!` | `¬` |
| Conjunction | `&` | `∧` |
| Disjunction | `\|` | `∨` |
| Implication | `->` | `→` |
| Biconditional | `<->` | `↔` |

## Grammar

```ebnf
formula       = equivalence ;
equivalence   = implication, [ ( "<->" | "↔" ), implication ] ;
implication   = disjunction, [ ( "->" | "→" ), implication ] ;
disjunction   = conjunction, { ( "|" | "∨" ), conjunction } ;
conjunction   = unary, { ( "&" | "∧" ), unary } ;
unary         = ( "!" | "¬" ), unary | atom ;
atom          = identifier | "(", formula, ")" ;
identifier    = letter, { letter | digit | "_" } ;
letter        = "A"…"Z" | "a"…"z" ;
digit         = "0"…"9" ;
```

Whitespace is allowed between tokens and does not affect the meaning of a formula. An identifier starts with an ASCII letter, followed by zero or more ASCII letters, digits, or underscores. Examples include `p`, `q`, `r`, `x1`, and `my_var`.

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
