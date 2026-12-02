import { formulaToLatex } from '../math'
import MathExpression from './MathExpression'

const symbols = [
  ['¬', 'negation'],
  ['∧', 'conjunction'],
  ['∨', 'disjunction'],
  ['→', 'implication'],
  ['↔', 'biconditional'],
  ['⊤', 'true constant'],
  ['⊥', 'false constant'],
  ['(', 'opening parenthesis'],
  [')', 'closing parenthesis'],
]

export default function SymbolToolbar({ onInsert }: { onInsert: (symbol: string) => void }) {
  return (
    <div className="pb-3">
      <div className="mb-2 flex flex-wrap items-baseline gap-x-3 gap-y-1">
        <p id="symbols-label" className="font-medium">Logical symbols</p>
        <a
          href={`${import.meta.env.BASE_URL}syntax/`}
          className="text-xs text-focus underline underline-offset-3 hover:text-ink"
        >
          See more for formula syntax
        </a>
      </div>
      <div role="group" aria-labelledby="symbols-label" className="grid max-w-92 grid-cols-9 gap-1 sm:gap-1.5">
        {symbols.map(([symbol, name]) => (
          <button
            key={symbol}
            type="button"
            aria-label={`Insert ${name}`}
            title={`Insert ${name}`}
            onClick={() => onInsert(symbol)}
            className="h-9 cursor-pointer rounded-control border border-divider bg-surface text-base leading-none hover:border-muted hover:bg-field"
          >
            <MathExpression latex={formulaToLatex(symbol)} />
          </button>
        ))}
      </div>
    </div>
  )
}
