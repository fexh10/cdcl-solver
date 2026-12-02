import type { SolveRequest, SolveResponse } from '../api'
import { formulaToLatex } from '../math'
import Counterexample from './Counterexample'
import MathExpression from './MathExpression'
import Statistics from './Statistics'

export type SolveState =
  | { phase: 'idle' }
  | { phase: 'solving' }
  | { phase: 'success'; result: SolveResponse; problem: SolveRequest }
  | { phase: 'error'; message: string }

export default function ResultPanel({ state }: { state: SolveState }) {
  const result = state.phase === 'success' ? state.result : null

  return (
    <section aria-labelledby="result-title" className="mt-8 min-w-0 md:mt-0 md:border-l md:border-divider md:pl-8 lg:pl-12">
      <h2 id="result-title" className="border-b border-divider pb-4 text-2xl font-semibold tracking-tight">
        Result
      </h2>

      <div aria-live="polite" aria-atomic="true" className="mt-6">
        {state.phase === 'idle' && (
          <p className="text-muted">Results will appear here after you solve a problem.</p>
        )}
        {state.phase === 'solving' && (
          <p className="text-muted">Solving the submitted problem…</p>
        )}
        {state.phase === 'success' && (
          <>
            <p className={`flex items-center gap-2 text-xs font-semibold ${state.result.status === 'UNSAT' ? 'text-entailed' : 'text-countermodel'}`}>
              <span aria-hidden="true" className="size-1.5 rounded-full bg-current" />
              {state.result.status}
            </p>
            <p className="mt-2 overflow-x-auto text-xl sm:text-2xl">
              <MathExpression latex={formulaToLatex(`Γ ${state.result.entails ? '⊨' : '⊭'} ${state.problem.conclusion}`)} />
            </p>
            <p className="mt-2 text-muted">
              {state.result.entails
                ? 'The conclusion follows from the premises.'
                : 'The conclusion does not follow from the premises.'}
            </p>
          </>
        )}
      </div>

      {state.phase === 'error' && (
        <div role="alert" className="border-l-2 border-error pl-3">
          <p className="font-medium text-error">Solve failed</p>
          <p className="mt-1 wrap-anywhere whitespace-pre-line text-ink">{state.message}</p>
        </div>
      )}

      {result && <Statistics statistics={result.statistics} />}
      {result?.status === 'SAT' && result.counterexample !== null && (
        <Counterexample assignment={result.counterexample} />
      )}
    </section>
  )
}
