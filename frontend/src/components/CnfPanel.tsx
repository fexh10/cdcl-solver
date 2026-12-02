import { ChevronRight } from 'lucide-react'
import { Fragment, useState } from 'react'

import type { CNFEncoding, SolveRequest } from '../api'
import { Clause, Literal, parenthesizeBinaryFormula } from './Literals'

const unicodeTokens: Record<string, string> = {
  '!': '¬', '&': '∧', '|': '∨', '->': '→', '<->': '↔',
  True: '⊤', top: '⊤', False: '⊥', bot: '⊥',
}

function displayFormula(formula: string): string {
  return formula.trim().replace(/[A-Za-z][A-Za-z0-9_]*|<->|->|[!&|]/g, (token) => (
    Object.hasOwn(unicodeTokens, token) ? unicodeTokens[token] : token
  ))
}

function formatReduction({ gamma, conclusion }: SolveRequest) {
  const premises = gamma.map(displayFormula)
  const premiseSet = premises.length === 0 ? '∅' : `{${premises.join(', ')}}`
  const negation = `¬${parenthesizeBinaryFormula(displayFormula(conclusion))}`

  return {
    notation: `Γ ∪ {¬A} = ${premiseSet} ∪ {${negation}}`,
    conjunction: [...premises.map(parenthesizeBinaryFormula), negation].join(' ∧ '),
  }
}

export default function CnfPanel({ encoding, problem }: { encoding: CNFEncoding; problem: SolveRequest }) {
  const [open, setOpen] = useState(true)
  const reduction = open ? formatReduction(problem) : null
  const definitions = open ? Object.entries(encoding.auxiliary_definitions).sort(([left], [right]) => (
    Number(left) - Number(right)
  )) : []
  const labels = { variables: encoding.variables, auxiliaryDefinitions: encoding.auxiliary_definitions }

  return (
    <section aria-labelledby="cnf-title" className="mt-8 min-w-0 border-t border-divider pt-6 sm:mt-10 md:col-span-2">
      <h2 id="cnf-title">
        <button
          type="button"
          aria-expanded={open}
          aria-controls="cnf-content"
          onClick={() => setOpen((value) => !value)}
          className="flex w-full cursor-pointer items-center gap-2 rounded-control text-left text-2xl font-semibold tracking-tight hover:bg-surface"
        >
          <ChevronRight aria-hidden="true" size={17} className={open ? 'rotate-90 text-muted' : 'text-muted'} />
          CNF encoding
        </button>
      </h2>

      <div id="cnf-content" hidden={!open}>
        {reduction && (
          <div className="mt-4 space-y-4">
            <section aria-labelledby="sat-reduction-title">
              <h3 id="sat-reduction-title" className="font-semibold">SAT reduction</h3>
              <p className="mt-2 font-mono wrap-anywhere whitespace-pre-wrap">{reduction.notation}</p>
            </section>

            <section aria-labelledby="propositional-formula-title" className="border-t border-divider pt-3">
              <h3 id="propositional-formula-title" className="font-semibold">Propositional formula</h3>
              <p className="mt-2 font-mono wrap-anywhere whitespace-pre-wrap">{reduction.conjunction}</p>
            </section>

            <section aria-labelledby="auxiliary-variables-title" className="border-t border-divider pt-3">
              <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
                <h3 id="auxiliary-variables-title" className="font-semibold">Auxiliary variables</h3>
                <p className="text-xs tabular-nums text-muted">
                  {definitions.length.toLocaleString('en')} {definitions.length === 1 ? 'auxiliary variable' : 'auxiliary variables'}
                </p>
              </div>
              {definitions.length > 0 && (
                <table aria-labelledby="auxiliary-variables-title" className="mt-2 w-full table-fixed text-left text-xs">
                  <thead className="border-b border-divider text-muted">
                    <tr>
                      <th scope="col" className="w-24 py-1.5 pr-3 font-medium">Variable</th>
                      <th scope="col" className="py-1.5 font-medium">Definition</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-divider font-mono">
                    {definitions.map(([id, formula]) => (
                      <tr key={id}>
                        <th scope="row" className="py-1.5 pr-3 align-top font-normal">
                          <Literal literal={Number(id)} labels={labels} />
                        </th>
                        <td className="py-1.5 wrap-anywhere">↔ {parenthesizeBinaryFormula(formula)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </section>

            <section aria-labelledby="tseitin-cnf-title" className="border-t border-divider pt-3">
              <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
                <h3 id="tseitin-cnf-title" className="font-semibold">Tseitin CNF</h3>
                <p className="text-xs tabular-nums text-muted">
                  {encoding.clauses.length.toLocaleString('en')} {encoding.clauses.length === 1 ? 'clause' : 'clauses'}
                </p>
              </div>
              <p className="mt-2 font-mono wrap-anywhere">
                {encoding.clauses.length === 0 ? '⊤' : encoding.clauses.map((clause, index) => (
                  <Fragment key={index}>
                    {index > 0 && ' '}
                    <span className="inline-block max-w-full align-top">
                      {index > 0 && '∧ '}
                      <Clause literals={clause} labels={labels} notation="disjunction" />
                    </span>
                  </Fragment>
                ))}
              </p>
            </section>
          </div>
        )}
      </div>
    </section>
  )
}
