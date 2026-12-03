import { ChevronDown, Download, LoaderCircle, Play, Plus, Upload, X } from 'lucide-react'
import {
  memo, useCallback, useLayoutEffect, useRef, useState,
  type ChangeEvent, type FocusEvent, type InputEvent, type SubmitEvent,
} from 'react'

import type { SolveRequest } from '../api'
import { problemExamples, type ProblemFormulas } from '../examples'
import SymbolToolbar from './SymbolToolbar'

const formulaClass = 'w-full min-w-0 rounded-control border border-divider bg-field px-3 font-mono text-base placeholder:text-muted sm:text-sm'
const secondaryButtonClass = 'inline-flex min-h-8 items-center gap-1.5 rounded-control border border-divider bg-surface px-2.5 text-xs font-medium text-ink enabled:cursor-pointer enabled:hover:border-muted enabled:hover:bg-field disabled:cursor-not-allowed disabled:opacity-50'
const selectClass = 'h-10 w-full appearance-none rounded-control border border-divider bg-field pr-9 pl-3 text-base enabled:cursor-pointer enabled:hover:border-muted disabled:cursor-not-allowed disabled:opacity-75 sm:text-sm'
const selectChevronClass = 'pointer-events-none absolute top-1/2 right-3 -translate-y-1/2 text-muted'
const collapsedPremiseHeight = 300

type FormulaElement = HTMLInputElement | HTMLTextAreaElement

interface FormulaInputProps {
  id: string
  name: 'gamma' | 'conclusion'
  initialValue: string
  placeholder: string
  inputRef: (input: FormulaElement | null) => void
  onFocus: (event: FocusEvent<FormulaElement>) => void
  onInput?: (event: InputEvent<FormulaElement>) => void
}

interface ProblemEditorProps {
  solving: boolean
  onProblemLoad: () => void
  onSolve: (problem: SolveRequest) => void
}

function hasFormula(value: string) {
  return value.trim() !== ''
}

function readFormulas(fields: FormData): ProblemFormulas {
  return {
    gamma: fields.getAll('gamma').map(String).filter(hasFormula),
    conclusion: String(fields.get('conclusion') ?? ''),
  }
}

function parseProblemJson(source: string): ProblemFormulas {
  let data: unknown
  try {
    data = JSON.parse(source)
  } catch {
    throw new Error('The selected file contains invalid JSON.')
  }

  if (typeof data !== 'object' || data === null || Array.isArray(data)) {
    throw new Error('The JSON must contain a problem object.')
  }
  if (!('gamma' in data) || !Array.isArray(data.gamma) || !data.gamma.every((item) => typeof item === 'string')) {
    throw new Error('The "gamma" field must be an array of strings.')
  }
  if (!('conclusion' in data) || typeof data.conclusion !== 'string' || !hasFormula(data.conclusion)) {
    throw new Error('The "conclusion" field must be a non-empty string.')
  }

  return { gamma: data.gamma, conclusion: data.conclusion }
}

const FormulaInput = memo(function FormulaInput({ id, name, initialValue, placeholder, inputRef, onFocus, onInput }: FormulaInputProps) {
  const props = {
    id,
    name,
    defaultValue: initialValue,
    placeholder,
    ref: inputRef,
    spellCheck: false,
    autoCapitalize: 'off',
    onFocus,
    onInput,
    required: name === 'conclusion',
  }

  if (/[\r\n]/.test(initialValue)) {
    return <textarea {...props} rows={2} className={`${formulaClass} resize-y py-2`} />
  }
  return <input {...props} type="text" className={`h-10 ${formulaClass}`} />
})

interface PremiseRowProps {
  id: number
  number: number
  initialValue: string
  neighborId: number | undefined
  onRegister: (id: number, input: FormulaElement | null) => void
  onFocus: (event: FocusEvent<FormulaElement>) => void
  onRemove: (id: number, neighborId: number | undefined) => void
}

const PremiseRow = memo(function PremiseRow({ id, number, initialValue, neighborId, onRegister, onFocus, onRemove }: PremiseRowProps) {
  const inputRef = useCallback((input: FormulaElement | null) => onRegister(id, input), [id, onRegister])
  const inputId = `premise-${id}`

  return (
    <li className="col-span-full grid grid-cols-subgrid items-center">
      <span aria-hidden="true" className="text-right font-mono text-xs tabular-nums text-muted">{number}</span>
      <label htmlFor={inputId} className="sr-only">Premise {number}</label>
      <FormulaInput
        id={inputId}
        inputRef={inputRef}
        name="gamma"
        initialValue={initialValue}
        placeholder="p → q"
        onFocus={onFocus}
      />
      <button
        type="button"
        aria-label={`Remove premise ${number}`}
        title={`Remove premise ${number}`}
        onClick={() => onRemove(id, neighborId)}
        className="grid size-8 cursor-pointer place-items-center rounded-control text-muted hover:bg-surface hover:text-ink"
      >
        <X aria-hidden="true" size={16} />
      </button>
    </li>
  )
})

export default function ProblemEditor({ solving, onProblemLoad, onSolve }: ProblemEditorProps) {
  const [premises, setPremises] = useState([{ id: 1, initialValue: '' }])
  const [conclusion, setConclusion] = useState({ id: 0, initialValue: '' })
  const [hasConclusion, setHasConclusion] = useState(false)
  const [importing, setImporting] = useState(false)
  const [importError, setImportError] = useState('')
  const [premisesOverflow, setPremisesOverflow] = useState(false)
  const [premisesExpanded, setPremisesExpanded] = useState(false)
  const nextId = useRef(2)
  const pendingFocus = useRef<number | null>(null)
  const form = useRef<HTMLFormElement>(null)
  const fileInput = useRef<HTMLInputElement>(null)
  const premiseViewport = useRef<HTMLDivElement>(null)
  const premiseList = useRef<HTMLOListElement>(null)
  const premiseInputs = useRef(new Map<number, FormulaElement>())
  const conclusionInput = useRef<FormulaElement>(null)
  const lastFormula = useRef<FormulaElement>(null)
  const busy = solving || importing

  useLayoutEffect(() => {
    const list = premiseList.current
    if (!list) return

    const measurePremises = () => {
      const overflows = list.offsetHeight > collapsedPremiseHeight
      setPremisesOverflow(overflows)
      if (!overflows) setPremisesExpanded(false)
    }

    measurePremises()
    const observer = new ResizeObserver(measurePremises)
    observer.observe(list)
    return () => observer.disconnect()
  }, [])

  const registerPremise = useCallback((id: number, input: FormulaElement | null) => {
    if (!input) {
      premiseInputs.current.delete(id)
      return
    }

    premiseInputs.current.set(id, input)
    if (pendingFocus.current === id) {
      pendingFocus.current = null
      input.focus({ preventScroll: true })
      input.scrollIntoView({ block: 'nearest', inline: 'nearest' })
    }
  }, [])

  function addPremise() {
    const id = nextId.current++
    pendingFocus.current = id
    setPremises((current) => [...current, { id, initialValue: '' }])
  }

  const removePremise = useCallback((id: number, neighborId: number | undefined) => {
    const focusTarget = neighborId === undefined ? conclusionInput.current : premiseInputs.current.get(neighborId)

    setPremises((current) => current.filter((premise) => premise.id !== id))
    focusTarget?.focus()
  }, [])

  const rememberFormula = useCallback((event: FocusEvent<FormulaElement>) => {
    lastFormula.current = event.currentTarget
  }, [])

  function insertSymbol(symbol: string) {
    const active = lastFormula.current
    const input = active?.isConnected ? active : conclusionInput.current
    if (!input) return

    const start = input === active ? (input.selectionStart ?? input.value.length) : input.value.length
    const end = input === active ? (input.selectionEnd ?? start) : start

    input.focus()
    input.setRangeText(symbol, start, end, 'end')
    if (input === conclusionInput.current) {
      setHasConclusion(hasFormula(input.value))
    }
  }

  function loadProblem({ gamma, conclusion }: ProblemFormulas) {
    pendingFocus.current = null
    if (premiseViewport.current) premiseViewport.current.scrollTop = 0
    setPremisesExpanded(false)
    setPremises(gamma.filter(hasFormula).map((initialValue) => ({ id: nextId.current++, initialValue })))
    setConclusion({ id: nextId.current++, initialValue: conclusion })
    setHasConclusion(hasFormula(conclusion))
    setImportError('')
    onProblemLoad()
  }

  function loadExample(event: ChangeEvent<HTMLSelectElement>) {
    const name = event.currentTarget.value
    const example = problemExamples.find((item) => item.name === name)
    if (!busy && example) loadProblem(example.problem)
  }

  async function importProblem(event: ChangeEvent<HTMLInputElement>) {
    const file = event.currentTarget.files?.[0]
    event.currentTarget.value = ''
    if (!file || busy) return

    setImporting(true)
    try {
      const source = await file.text().catch(() => {
        throw new Error('Could not read the selected file.')
      })
      loadProblem(parseProblemJson(source))
    } catch (error) {
      setImportError(error instanceof Error ? error.message : 'Could not import the selected file.')
    } finally {
      setImporting(false)
    }
  }

  function exportProblem() {
    if (busy || !form.current) return

    const problem = readFormulas(new FormData(form.current))
    if (!hasFormula(problem.conclusion)) return

    const file = new Blob([JSON.stringify(problem, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(file)
    const link = document.createElement('a')
    link.href = url
    link.download = 'problem.json'
    document.body.append(link)
    link.click()
    link.remove()
    window.setTimeout(() => URL.revokeObjectURL(url), 1000)
  }

  function submitProblem(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault()
    if (busy) return

    const fields = new FormData(event.currentTarget)
    const problem = readFormulas(fields)
    if (!hasFormula(problem.conclusion)) return

    setImportError('')
    onSolve({
      ...problem,
      heuristic: fields.get('heuristic') === 'first' ? 'first' : 'vsids',
      trace: fields.has('trace') || undefined,
      show_cnf: fields.has('show_cnf') || undefined,
    })
  }

  return (
    <section aria-labelledby="editor-title" className="min-w-0 md:pr-8 lg:pr-12">
      <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-2 border-b border-divider pb-4">
        <h1 id="editor-title" className="text-2xl font-semibold tracking-tight">Entailment problem</h1>
        <div className="ml-auto flex flex-wrap justify-end gap-2">
          <input ref={fileInput} type="file" accept=".json,application/json" onChange={importProblem} disabled={busy} hidden />
          <button type="button" className={secondaryButtonClass} disabled={busy} onClick={() => fileInput.current?.click()}>
            <Upload aria-hidden="true" size={14} />
            Import JSON
          </button>
          <button type="button" className={secondaryButtonClass} disabled={busy || !hasConclusion} onClick={exportProblem}>
            <Download aria-hidden="true" size={14} />
            Export JSON
          </button>
        </div>
      </div>

      {importError && (
        <div role="alert" className="mt-4 border-l-2 border-error pl-3">
          <p className="font-medium text-error">Import failed</p>
          <p className="mt-1 wrap-anywhere whitespace-pre-line text-ink">{importError}</p>
        </div>
      )}

      <form ref={form} className="mt-6 space-y-6" noValidate autoComplete="off" onSubmit={submitProblem}>
        <div className="space-y-4">
          <div className="relative max-w-80">
            <select
              aria-label="Load example"
              value=""
              onChange={loadExample}
              disabled={busy}
              className={selectClass}
            >
              <option value="" disabled>Load example...</option>
              {problemExamples.map(({ name, expectedOutcome }) => (
                <option key={name} value={name}>{name} — {expectedOutcome}</option>
              ))}
            </select>
            <ChevronDown aria-hidden="true" size={15} className={selectChevronClass} />
          </div>
          <SymbolToolbar onInsert={insertSymbol} />
        </div>

        <fieldset aria-labelledby="premises-title" className="min-w-0">
          <legend className="mb-2 w-full">
            <span className="flex flex-wrap items-center justify-between gap-x-2 gap-y-1">
              <span id="premises-title" className="font-medium">
                Premises <span className="text-muted">(Γ)</span>{' '}
                <span className="ml-2 text-xs font-normal tabular-nums text-muted">{premises.length.toLocaleString('en')}</span>
              </span>
              {premisesOverflow && (
                <button
                  type="button"
                  aria-controls="premise-list"
                  aria-expanded={premisesExpanded}
                  className={secondaryButtonClass}
                  onClick={() => setPremisesExpanded((expanded) => !expanded)}
                >
                  <ChevronDown aria-hidden="true" size={14} className={premisesExpanded ? 'rotate-180' : undefined} />
                  {premisesExpanded ? 'Collapse' : 'Expand'}
                </button>
              )}
            </span>
          </legend>
          {premises.length === 0 && (
            <p className="mb-2 text-sm text-muted">No premises added.</p>
          )}
          <div
            id="premise-list"
            ref={premiseViewport}
            hidden={premises.length === 0}
            role="region"
            aria-label="Premise list"
            tabIndex={premisesOverflow ? 0 : undefined}
            className="premise-scroll relative -m-1 scroll-p-1 overflow-x-hidden overflow-y-auto focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
            style={{ maxHeight: premisesExpanded ? 'max(450px, 70dvh)' : collapsedPremiseHeight }}
          >
            <ol ref={premiseList} className="grid grid-cols-[minmax(1.25rem,max-content)_minmax(0,1fr)_2rem] gap-2 p-1">
              {premises.map(({ id, initialValue }, index) => (
                <PremiseRow
                  key={id}
                  id={id}
                  number={index + 1}
                  initialValue={initialValue}
                  neighborId={premises[index + 1]?.id ?? premises[index - 1]?.id}
                  onRegister={registerPremise}
                  onFocus={rememberFormula}
                  onRemove={removePremise}
                />
              ))}
            </ol>
          </div>
          <button
            type="button"
            onClick={addPremise}
            className={`mt-2 ${secondaryButtonClass}`}
          >
            <Plus aria-hidden="true" size={14} />
            Add premise
          </button>
        </fieldset>

        <div>
          <label htmlFor="conclusion" className="mb-2 block font-medium">
            Conclusion <span className="text-muted">(A)</span>
          </label>
          <FormulaInput
            key={conclusion.id}
            id="conclusion"
            inputRef={(input) => { conclusionInput.current = input }}
            name="conclusion"
            initialValue={conclusion.initialValue}
            placeholder="q"
            onFocus={rememberFormula}
            onInput={(event) => setHasConclusion(hasFormula(event.currentTarget.value))}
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
                className={selectClass}
              >
                <option value="vsids">VSIDS</option>
                <option value="first">First Unassigned</option>
              </select>
              <ChevronDown aria-hidden="true" size={15} className={selectChevronClass} />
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
            disabled={busy || !hasConclusion}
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
