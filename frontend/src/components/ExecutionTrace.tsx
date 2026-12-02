import { ChevronRight } from 'lucide-react'
import { memo, useCallback, useMemo, useState, type ReactNode } from 'react'

import type { TraceEvent } from '../api'
import { Clause, Literal, type LiteralLabels } from './Literals'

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

function renderAssignment(literal: number | null, labels: LiteralLabels): ReactNode {
  if (literal === null) return null
  return <><Literal literal={Math.abs(literal)} labels={labels} />{' = '}{literal > 0 ? 'True' : 'False'}</>
}

function describeEvent(
  event: TraceEvent,
  labels: LiteralLabels,
): { label: ReactNode; detail?: ReactNode; color?: string } | null {
  switch (event.kind) {
    case 'initial_propagation':
      return { label: 'Initial unit propagation' }
    case 'decision':
      return { label: 'Decide', detail: renderAssignment(event.literal, labels) }
    case 'propagation':
    case 'asserting':
      return {
        label: event.kind === 'propagation' ? 'Propagate' : 'Assert',
        detail: <>{renderAssignment(event.literal, labels)}{' from '}<Clause literals={event.clause} labels={labels} /></>,
      }
    case 'conflict':
      return {
        label: 'Conflict',
        detail: <Clause literals={event.clause} labels={labels} />,
        color: 'text-countermodel',
      }
    case 'resolution':
      return {
        label: event.pivot === null ? 'Resolve' : (
          <>Resolve on <span className="font-mono"><Literal literal={event.pivot} labels={labels} /></span></>
        ),
        detail: <Clause literals={event.clause} labels={labels} />,
      }
    case 'first_uip':
      return { label: 'First-UIP', detail: renderAssignment(event.literal, labels) }
    case 'learned_clause':
      return {
        label: 'Learned clause',
        detail: <Clause literals={event.clause} labels={labels} />,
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
  labels: LiteralLabels
  toggle: (index: number) => void
}

const DecisionLevel = memo(function DecisionLevel({ group, index, open, labels, toggle }: DecisionLevelProps) {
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
                const row = describeEvent(event, labels)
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
  labels: LiteralLabels
  truncated: boolean
}

const controlClass = 'min-h-8 cursor-pointer rounded-control border border-divider px-2.5 text-xs font-medium text-muted hover:bg-surface hover:text-ink'

export default function ExecutionTrace({ events, labels, truncated }: ExecutionTraceProps) {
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
              labels={labels}
              open={!collapsed.has(index)}
              toggle={toggle}
            />
          ))}
        </div>
      )}
    </section>
  )
}
