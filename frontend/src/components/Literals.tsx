import type { ReactNode } from 'react'

import type { CNFEncoding, SolveResponse } from '../api'
import { variableToLatex } from '../math'
import MathExpression from './MathExpression'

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

function literalToLatex(literal: number, labels: LiteralLabels): string {
  const id = Math.abs(literal)
  const name = variableToLatex(labels.variables?.[id] ?? String(id))
  return literal < 0 ? `\\neg ${name}` : name
}

function hasDefinition(literal: number, labels: LiteralLabels): boolean {
  return labels.auxiliaryDefinitions?.[Math.abs(literal)] !== undefined
}

export function Literal({ literal, labels }: { literal: number; labels: LiteralLabels }) {
  const math = <MathExpression latex={literalToLatex(literal, labels)} />
  if (!hasDefinition(literal, labels)) return math

  return (
    <button
      type="button"
      data-auxiliary-id={Math.abs(literal)}
      className="inline cursor-help text-focus underline decoration-dotted underline-offset-2 hover:decoration-solid"
    >
      {math}
    </button>
  )
}

export function Assignment({ literal, labels }: { literal: number | null; labels: LiteralLabels }) {
  if (literal === null) return null
  const id = Math.abs(literal)
  const truth = literal > 0 ? '\\mathrm{True}' : '\\mathrm{False}'
  if (!hasDefinition(id, labels)) {
    return <MathExpression latex={`${literalToLatex(id, labels)} = ${truth}`} />
  }
  return <><Literal literal={id} labels={labels} /><MathExpression latex={`\\;= ${truth}`} /></>
}

export function Clause({ literals, labels }: { literals: readonly number[]; labels: LiteralLabels }) {
  if (literals.length === 0) return <MathExpression latex="\bot" />
  if (!literals.some((literal) => hasDefinition(literal, labels))) {
    return <MathExpression latex={`(${literals.map((literal) => literalToLatex(literal, labels)).join(' \\lor ')})`} />
  }

  // Keep the surrounding math together and split only at inspectable literals.
  const parts: ReactNode[] = []
  let run = '('
  for (const [index, literal] of literals.entries()) {
    if (index > 0) run += '\\:\\mathord{\\lor}\\:\\allowbreak '
    if (hasDefinition(literal, labels)) {
      parts.push(<MathExpression key={`before-${index}`} latex={run} />)
      if (index > 0) parts.push(<wbr key={`break-${index}`} />)
      parts.push(<Literal key={index} literal={literal} labels={labels} />)
      run = ''
    } else {
      run += literalToLatex(literal, labels)
    }
  }
  parts.push(<MathExpression key="end" latex={`${run})`} />)
  return parts
}
