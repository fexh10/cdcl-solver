const aliases = new Map([
  ['!', '¬'], ['&', '∧'], ['|', '∨'], ['->', '→'], ['<->', '↔'],
  ['not', '¬'], ['and', '∧'], ['or', '∨'], ['implies', '→'], ['iff', '↔'],
  ['True', '⊤'], ['top', '⊤'], ['False', '⊥'], ['bot', '⊥'],
])

const symbols = new Map([
  ['¬', '\\neg'], ['∧', '\\land'], ['∨', '\\lor'], ['→', '\\to'], ['↔', '\\leftrightarrow'],
  ['⊤', '\\top'], ['⊥', '\\bot'], ['Γ', '\\Gamma'], ['⊨', '\\models'], ['⊭', '\\not\\models'],
  ['∪', '\\cup'], ['∅', '\\emptyset'], ['{', '\\{'], ['}', '\\}'],
  ['(', '('], [')', ')'], [',', ','], ['=', '='],
])

const formulaTokens = /<->|->|τ[0-9]+|[A-Za-z][A-Za-z0-9_]*|[0-9]+|[^\s]/gu

export function unicodeFormula(formula: string): string {
  return formula.trim().replace(formulaTokens, (token) => aliases.get(token) ?? token)
}

export function variableToLatex(name: string): string {
  const auxiliary = /^τ([0-9]+)$/.exec(name)
  if (auxiliary) return `\\tau_{${auxiliary[1]}}`
  if (/^[A-Za-z][A-Za-z0-9_]*$/.test(name)) {
    return name.length === 1 ? name : `\\mathit{${name.replaceAll('_', '\\_')}}`
  }
  if (/^[0-9]+$/.test(name)) return name
  return '\\mathord{?}'
}

export function formulaToLatex(formula: string): string {
  return (formula.match(formulaTokens) ?? [])
    .map((token) => symbols.get(aliases.get(token) ?? token) ?? variableToLatex(token))
    .join(' ')
}
