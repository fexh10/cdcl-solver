# Propositional formula syntax

Formulas use propositional variables, parentheses, logical operators, and truth constants. Spellings in the same row are equivalent.

| Meaning | ASCII symbol | Unicode symbol | Textual form |
| --- | --- | --- | --- |
| Negation | `!` | `¬` | `not` |
| Conjunction | `&` | `∧` | `and` |
| Disjunction | `\|` | `∨` | `or` |
| Implication | `->` | `→` | `implies` |
| Biconditional | `<->` | `↔` | `iff` |
| Always true | — | `⊤` | `True`, `top` |
| Always false | — | `⊥` | `False`, `bot` |

## Grammar

```ebnf
formula       = equivalence ;
equivalence   = implication, [ ( "<->" | "↔" | "iff" ), implication ] ;
implication   = disjunction, [ ( "->" | "→" | "implies" ), implication ] ;
disjunction   = conjunction, { ( "|" | "∨" | "or" ), conjunction } ;
conjunction   = unary, { ( "&" | "∧" | "and" ), unary } ;
unary         = ( "!" | "¬" | "not" ), unary | atom ;
atom          = identifier | constant | "(", formula, ")" ;
constant      = "True" | "top" | "⊤" | "False" | "bot" | "⊥" ;
identifier    = letter, { letter | digit | "_" } ;
letter        = "A"…"Z" | "a"…"z" ;
digit         = "0"…"9" ;
```

Whitespace is allowed between tokens and does not affect the meaning of a formula. An identifier starts with an ASCII letter, followed by zero or more ASCII letters, digits, or underscores. Examples include `p`, `q`, `r`, `x1`, and `my_var`.

The operator keywords `not`, `and`, `or`, `implies`, and `iff` and the constants `True`, `top`, `False`, and `bot` are case-sensitive reserved words. They match only complete identifiers. Names such as `android`, `if`, `implies_value`, `AND`, `TrueValue`, `topology`, `bottom`, and `true` are valid variables.

Constants are formulas on their own and can appear anywhere a variable can. For example, `top & (p ∨ ⊥)` and `True & (p | False)` are equivalent.

## Precedence and associativity

Operators are listed from highest to lowest precedence:

| Operator | Associativity | Grouping example |
| --- | --- | --- |
| `!` / `¬` / `not` | Right (prefix) | `¬¬p` means `¬(¬p)` |
| `&` / `∧` / `and` | Left | `p ∧ q ∧ r` means `(p ∧ q) ∧ r` |
| `\|` / `∨` / `or` | Left | `p ∨ q ∨ r` means `(p ∨ q) ∨ r` |
| `->` / `→` / `implies` | Right | `p implies q implies r` means `p implies (q implies r)` |
| `<->` / `↔` / `iff` | None | `p iff q iff r` requires parentheses |

Parentheses override precedence.
`p ∨ q ∧ ¬r` groups as `p ∨ (q ∧ (¬r))`. A chain of biconditionals must be grouped explicitly, as in `(p ↔ q) ↔ r` or `p ↔ (q ↔ r)`.

ASCII, Unicode, and textual operators can be mixed in one formula. For example, `!(p & q) -> r`, `¬(p ∧ q) → r`, and `not (p ∧ q) -> r` have the same meaning.

## JSON input format

The CLI and the web UI use the same JSON format for entailment problems.

```json
{
  "gamma": ["p → q", "p"],
  "conclusion": "q"
}
```

The `gamma` array contains propositional formula strings for the premises. The `conclusion` field is a non-empty formula string. ASCII, Unicode, and textual operators work inside JSON strings, so `"p -> q"`, `"p → q"`, and `"p implies q"` are equivalent.

Use an empty `gamma` array for a problem with no premises.

```json
{
  "gamma": [],
  "conclusion": "p → p"
}
```
