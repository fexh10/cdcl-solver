import { ChevronRight } from 'lucide-react'
import { memo, useCallback, useMemo, useState, type ReactNode } from 'react'

import type { SolveResponse, TraceEvent } from '../api'

type TraceVariables = SolveResponse['trace_variables']

interface TraceGroup {
  level: number
  events: TraceEvent[]
}

function groupByLevel(events: readonly TraceEvent[]): TraceGroup[] {
  const groups: TraceGroup[] = []

  for (const event of events) {
    let group = groups.at(-1)
    if (!group || group.level !== event.level || event.kind === 'decision_level') {
      group = { level: event.level, events: [] }
      groups.push(group)
    }
    if (event.kind !== 'decision_level') group.events.push(event)
  }

  return groups
}

function variableName(id: number, variables: TraceVariables): string {
  return variables?.[id] ?? String(id)
}

function formatAssignment(literal: number | null, variables: TraceVariables): string {
  if (literal === null) return ''
  return `${variableName(Math.abs(literal), variables)} = ${literal > 0 ? 'True' : 'False'}`
}

function formatLiteral(literal: number, variables: TraceVariables): string {
  const name = variableName(Math.abs(literal), variables)
  return literal < 0 ? `¬${name}` : name
}

function formatClause(clause: readonly number[], variables: TraceVariables): string {
  return `{${clause.map((literal) => formatLiteral(literal, variables)).join(', ')}}`
}

function describeEvent(
  event: TraceEvent,
  variables: TraceVariables,
): { label: ReactNode; detail?: string; color?: string } | null {
  switch (event.kind) {
    case 'initial_propagation':
      return { label: 'Initial unit propagation' }
    case 'decision':
      return { label: 'Decide', detail: formatAssignment(event.literal, variables) }
    case 'propagation':
    case 'asserting':
      return {
        label: event.kind === 'propagation' ? 'Propagate' : 'Assert',
        detail: `${formatAssignment(event.literal, variables)} from ${formatClause(event.clause, variables)}`,
      }
    case 'conflict':
      return {
        label: 'Conflict',
        detail: formatClause(event.clause, variables),
        color: 'text-countermodel',
      }
    case 'resolution':
      return {
        label: event.pivot === null ? 'Resolve' : (
          <>Resolve on <span className="font-mono">{variableName(event.pivot, variables)}</span></>
        ),
        detail: formatClause(event.clause, variables),
      }
    case 'first_uip':
      return { label: 'First-UIP', detail: formatAssignment(event.literal, variables) }
    case 'learned_clause':
      return {
        label: 'Learned clause',
        detail: formatClause(event.clause, variables),
        color: 'text-entailed',
      }
    case 'backjump':
      return {
        label: 'Backjump',
        detail: event.target_level === null ? undefined : `Level ${event.level} → ${event.target_level}`,
        color: 'text-focus',
      }
    case 'outcome':
      return {
        label: 'Result',
        detail: event.satisfiable === null ? undefined : (event.satisfiable ? 'SAT' : 'UNSAT'),
      }
    case 'decision_level':
      return null
  }
}

interface DecisionLevelProps {
  group: TraceGroup
  index: number
  open: boolean
  variables: TraceVariables
  toggle: (index: number) => void
}

const DecisionLevel = memo(function DecisionLevel({ group, index, open, variables, toggle }: DecisionLevelProps) {
  const panelId = `trace-level-${index}`

  return (
    <div className="border-b border-divider">
      <h3>
        <button
          type="button"
          aria-expanded={open}
          aria-controls={panelId}
          onClick={() => toggle(index)}
          className="flex w-full cursor-pointer items-center gap-2 rounded-control px-1 py-2 text-left font-semibold hover:bg-surface"
        >
          <ChevronRight aria-hidden="true" size={15} className={open ? 'rotate-90 text-muted' : 'text-muted'} />
          Level {group.level}
        </button>
      </h3>

      <div id={panelId} hidden={!open}>
        {open && (
          group.events.length > 0 ? (
            <ol className="space-y-2 pb-3 pl-7 text-xs sm:space-y-1">
              {group.events.map((event, eventIndex) => {
                const row = describeEvent(event, variables)
                return row && (
                  <li
                    key={eventIndex}
                    className="grid gap-y-0.5 sm:grid-cols-[minmax(0,10rem)_minmax(0,1fr)] sm:gap-x-4"
                  >
                    <span className={`font-medium wrap-anywhere ${row.color ?? 'text-muted'}`}>
                      {row.label}
                    </span>
                    {row.detail && <span className="font-mono wrap-anywhere">{row.detail}</span>}
                  </li>
                )
              })}
            </ol>
          ) : (
            <p className="pb-3 pl-7 text-xs text-muted">No events collected at this level.</p>
          )
        )}
      </div>
    </div>
  )
})

interface ExecutionTraceProps {
  events: readonly TraceEvent[]
  variables: TraceVariables
  truncated: boolean
}

const controlClass = 'min-h-8 cursor-pointer rounded-control border border-divider px-2.5 text-xs font-medium text-muted hover:bg-surface hover:text-ink'

export default function ExecutionTrace({ events, variables, truncated }: ExecutionTraceProps) {
  const groups = useMemo(() => groupByLevel(events), [events])
  const [collapsed, setCollapsed] = useState<Set<number>>(() => new Set())
  const toggle = useCallback((index: number) => {
    setCollapsed((current) => {
      const next = new Set(current)
      if (!next.delete(index)) next.add(index)
      return next
    })
  }, [])

  return (
    <section aria-labelledby="execution-trace-title" className="mt-8 min-w-0 border-t border-divider pt-6 sm:mt-10 md:col-span-2">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 id="execution-trace-title" className="text-2xl font-semibold tracking-tight">Execution trace</h2>
          <p className="mt-1 text-xs tabular-nums text-muted">
            {events.length.toLocaleString('en')} {events.length === 1 ? 'event' : 'events'} collected
          </p>
        </div>
        {groups.length > 0 && (
          <div className="flex gap-2">
            <button type="button" className={controlClass} onClick={() => setCollapsed(new Set())}>
              Expand all
            </button>
            <button type="button" className={controlClass} onClick={() => setCollapsed(new Set(groups.keys()))}>
              Collapse all
            </button>
          </div>
        )}
      </div>

      {truncated && <p className="mt-3 text-xs text-countermodel">Trace truncated. Additional events were omitted.</p>}
      {groups.length > 0 && (
        <div className="mt-4 border-t border-divider">
          {groups.map((group, index) => (
            <DecisionLevel
              key={index}
              group={group}
              index={index}
              variables={variables}
              open={!collapsed.has(index)}
              toggle={toggle}
            />
          ))}
        </div>
      )}
    </section>
  )
}
