import { useRef, useState } from 'react'

import { solveProblem, type SolveRequest } from './api'
import AuxiliaryTooltips from './components/AuxiliaryTooltips'
import CnfPanel from './components/CnfPanel'
import ExecutionTrace from './components/ExecutionTrace'
import Header from './components/Header'
import ProblemEditor from './components/ProblemEditor'
import ResultPanel, { type SolveState } from './components/ResultPanel'

export default function App() {
  const [state, setState] = useState<SolveState>({ phase: 'idle' })
  const pending = useRef(false)
  const encoding = state.phase === 'success' ? state.result.cnf : null

  async function handleSolve(problem: SolveRequest) {
    if (pending.current) return

    pending.current = true
    setState({ phase: 'solving' })

    try {
      const result = await solveProblem(problem)
      setState({ phase: 'success', result, problem })
    } catch (error) {
      let message = 'The solve request failed. Please try again.'
      if (error instanceof TypeError) {
        message = 'Could not reach the solver. Check your connection and try again.'
      } else if (error instanceof SyntaxError) {
        message = 'The solver returned an unreadable response. Please try again.'
      } else if (error instanceof Error) {
        message = error.message
      }
      setState({ phase: 'error', message })
    } finally {
      pending.current = false
    }
  }

  return (
    <>
      <Header page="solver" />
      <main className="mx-auto grid max-w-6xl min-w-0 px-5 py-8 sm:px-8 sm:py-12 md:grid-cols-[minmax(0,1.18fr)_minmax(0,1fr)] lg:py-14">
        <ProblemEditor
          solving={state.phase === 'solving'}
          onImportSuccess={() => setState({ phase: 'idle' })}
          onSolve={handleSolve}
        />
        <ResultPanel state={state} />
        {state.phase === 'success' && (
          <AuxiliaryTooltips encoding={encoding}>
            {state.problem.show_cnf && encoding && <CnfPanel encoding={encoding} problem={state.problem} />}
            {state.result.trace && (
              <ExecutionTrace
                events={state.result.trace}
                labels={{
                  variables: state.result.trace_variables ?? encoding?.variables ?? null,
                  auxiliaryDefinitions: encoding?.auxiliary_definitions,
                }}
                truncated={state.result.trace_truncated}
              />
            )}
          </AuxiliaryTooltips>
        )}
      </main>
    </>
  )
}
