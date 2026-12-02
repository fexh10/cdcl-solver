import { Fragment } from 'react'

import type { CNFEncoding, SolveResponse } from '../api'

export interface LiteralLabels {
  variables: SolveResponse['trace_variables']
  auxiliaryDefinitions?: CNFEncoding['auxiliary_definitions']
}

export function parenthesizeBinaryFormula(formula: string): string {
  let depth = 0
  for (const character of formula) {
    if (character === '(') depth++
    else if (character === ')') depth--
    else if (depth === 0 && '∧∨→↔'.includes(character)) return `(${formula})`
  }
  return formula
}

export function Literal({ literal, labels }: { literal: number; labels: LiteralLabels }) {
  const id = Math.abs(literal)
  const name = labels.variables?.[id] ?? String(id)
  const text = literal < 0 ? `¬${name}` : name

  if (labels.auxiliaryDefinitions?.[id] === undefined) return text

  return (
    <button
      type="button"
      data-auxiliary-id={id}
      className="inline cursor-help text-focus underline decoration-dotted underline-offset-2 hover:decoration-solid"
    >
      {text}
    </button>
  )
}

export function Clause({
  literals,
  labels,
  notation = 'set',
}: { literals: readonly number[]; labels: LiteralLabels; notation?: 'set' | 'disjunction' }) {
  const disjunction = notation === 'disjunction'
  if (disjunction && literals.length === 0) return '⊥'

  return (
    <>
      {disjunction ? '(' : '{'}
      {literals.map((literal, index) => (
        <Fragment key={index}>
          {index > 0 && (disjunction ? ' ∨ ' : ', ')}
          <Literal literal={literal} labels={labels} />
        </Fragment>
      ))}
      {disjunction ? ')' : '}'}
    </>
  )
}
