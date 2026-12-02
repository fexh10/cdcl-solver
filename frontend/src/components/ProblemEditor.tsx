import { ChevronDown, LoaderCircle, Play, Plus, X } from 'lucide-react'
import { useRef, useState, type FocusEvent, type SubmitEvent } from 'react'

import type { SolveRequest } from '../api'
import SymbolToolbar from './SymbolToolbar'

const formulaClass = 'h-10 w-full min-w-0 rounded-control border border-divider bg-field px-3 font-mono text-base placeholder:text-muted sm:text-sm'
const initialConclusion = 'q'

interface ProblemEditorProps {
  solving: boolean
  onSolve: (problem: SolveRequest) => void
}

export default function ProblemEditor({ solving, onSolve }: ProblemEditorProps) {
  const [premises, setPremises] = useState([
    { id: 1, initialValue: 'p → q' },
    { id: 2, initialValue: 'p' },
  ])
  const [hasConclusion, setHasConclusion] = useState(Boolean(initialConclusion.trim()))
  const nextId = useRef(3)
  const pendingFocus = useRef<number | null>(null)
  const premiseInputs = useRef(new Map<number, HTMLInputElement>())
  const conclusionInput = useRef<HTMLInputElement>(null)
  const lastFormula = useRef<HTMLInputElement>(null)

  function registerPremise(id: number, input: HTMLInputElement | null) {
    if (!input) {
      premiseInputs.current.delete(id)
      return
    }

    premiseInputs.current.set(id, input)
    if (pendingFocus.current === id) {
      pendingFocus.current = null
      input.focus()
    }
  }

  function addPremise() {
    const id = nextId.current++
    pendingFocus.current = id
    setPremises((current) => [...current, { id, initialValue: '' }])
  }

  function removePremise(index: number) {
    const removed = premises[index]
    const neighbor = premises[index + 1] ?? premises[index - 1]
    const focusTarget = neighbor ? premiseInputs.current.get(neighbor.id) : conclusionInput.current

    setPremises((current) => current.filter((premise) => premise.id !== removed.id))
    focusTarget?.focus()
  }

  function rememberFormula(event: FocusEvent<HTMLInputElement>) {
    lastFormula.current = event.currentTarget
  }

  function insertSymbol(symbol: string) {
    const active = lastFormula.current
    const input = active?.isConnected ? active : conclusionInput.current
    if (!input) return

    const start = input === active ? (input.selectionStart ?? input.value.length) : input.value.length
    const end = input === active ? (input.selectionEnd ?? start) : start

    input.focus()
    input.setRangeText(symbol, start, end, 'end')
    if (input === conclusionInput.current) {
      setHasConclusion(Boolean(input.value.trim()))
    }
  }

  function submitProblem(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    const fields = new FormData(event.currentTarget)
    const conclusion = String(fields.get('conclusion') ?? '')
    if (!conclusion.trim()) return

    onSolve({
      gamma: fields.getAll('gamma').map(String).filter((premise) => premise.trim() !== ''),
      conclusion,
      heuristic: fields.get('heuristic') === 'first' ? 'first' : 'vsids',
      trace: fields.has('trace') || undefined,
      show_cnf: fields.has('show_cnf') || undefined,
    })
  }

  return (
    <section aria-labelledby="editor-title" className="min-w-0 md:pr-8 lg:pr-12">
      <h1 id="editor-title" className="border-b border-divider pb-4 text-2xl font-semibold tracking-tight">
        Entailment problem
      </h1>

      <form className="mt-6 space-y-6" noValidate autoComplete="off" onSubmit={submitProblem}>
        <SymbolToolbar onInsert={insertSymbol} />

        <fieldset className="min-w-0">
          <legend className="mb-2 font-medium">Premises <span className="text-muted">(Γ)</span></legend>
          {premises.length === 0 ? (
            <p className="mb-2 text-sm text-muted">No premises added.</p>
          ) : (
            <ol className="space-y-2">
              {premises.map(({ id, initialValue }, index) => (
                <li key={id} className="grid grid-cols-[1.25rem_minmax(0,1fr)_2rem] items-center gap-2">
                  <span aria-hidden="true" className="text-right font-mono text-xs tabular-nums text-muted">
                    {index + 1}
                  </span>
                  <label htmlFor={`premise-${id}`} className="sr-only">Premise {index + 1}</label>
                  <input
                    id={`premise-${id}`}
                    ref={(input) => registerPremise(id, input)}
                    type="text"
                    name="gamma"
                    defaultValue={initialValue}
                    placeholder="p ∧ q"
                    spellCheck={false}
                    autoCapitalize="off"
                    onFocus={rememberFormula}
                    className={formulaClass}
                  />
                  <button
                    type="button"
                    aria-label={`Remove premise ${index + 1}`}
                    title={`Remove premise ${index + 1}`}
                    onClick={() => removePremise(index)}
                    className="grid size-8 cursor-pointer place-items-center rounded-control text-muted hover:bg-surface hover:text-ink"
                  >
                    <X aria-hidden="true" size={16} />
                  </button>
                </li>
              ))}
            </ol>
          )}
          <button
            type="button"
            onClick={addPremise}
            className="mt-2 inline-flex min-h-8 cursor-pointer items-center gap-1.5 rounded-control border border-divider bg-surface px-2.5 text-xs font-medium text-ink hover:border-muted hover:bg-field"
          >
            <Plus aria-hidden="true" size={14} />
            Add premise
          </button>
        </fieldset>

        <div>
          <label htmlFor="conclusion" className="mb-2 block font-medium">
            Conclusion <span className="text-muted">(A)</span>
          </label>
          <input
            id="conclusion"
            ref={conclusionInput}
            type="text"
            name="conclusion"
            defaultValue={initialConclusion}
            placeholder="q"
            spellCheck={false}
            autoCapitalize="off"
            onFocus={rememberFormula}
            onInput={(event) => setHasConclusion(Boolean(event.currentTarget.value.trim()))}
            required
            className={formulaClass}
          />
        </div>

        <div className="flex flex-col gap-4 border-t border-divider pt-4 min-[440px]:flex-row min-[440px]:items-end min-[440px]:justify-between">
          <div className="min-w-0 min-[440px]:w-80">
            <label htmlFor="heuristic" className="mb-2 block font-medium">Branching heuristic</label>
            <div className="relative min-[440px]:max-w-52">
              <select
                id="heuristic"
                name="heuristic"
                defaultValue="vsids"
                className="h-10 w-full cursor-pointer appearance-none rounded-control border border-divider bg-field pr-9 pl-3 text-base hover:border-muted sm:text-sm"
              >
                <option value="vsids">VSIDS</option>
                <option value="first">First Unassigned</option>
              </select>
              <ChevronDown aria-hidden="true" size={15} className="pointer-events-none absolute top-1/2 right-3 -translate-y-1/2 text-muted" />
            </div>
            <div className="mt-3 flex flex-wrap gap-x-4 gap-y-1">
              <label className="inline-flex min-h-6 cursor-pointer items-center gap-2 text-muted hover:text-ink">
                <input type="checkbox" name="trace" className="size-4 shrink-0 cursor-pointer accent-action" />
                Execution trace
              </label>
              <label className="inline-flex min-h-6 cursor-pointer items-center gap-2 text-muted hover:text-ink">
                <input type="checkbox" name="show_cnf" className="size-4 shrink-0 cursor-pointer accent-action" />
                Show CNF encoding
              </label>
            </div>
          </div>
          <button
            type="submit"
            disabled={solving || !hasConclusion}
            className={`inline-flex min-h-10 min-w-37.5 shrink-0 cursor-pointer items-center justify-center gap-2 rounded-control bg-action px-4 font-semibold text-ink enabled:hover:bg-action/80 disabled:opacity-75 ${solving ? 'disabled:cursor-wait' : 'disabled:cursor-not-allowed'}`}
          >
            {solving ? (
              <LoaderCircle aria-hidden="true" size={15} className="motion-safe:animate-spin" />
            ) : (
              <Play aria-hidden="true" size={15} />
            )}
            {solving ? 'Solving…' : 'Solve problem'}
          </button>
        </div>
      </form>
    </section>
  )
}
