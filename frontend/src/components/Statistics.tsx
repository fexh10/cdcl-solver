import type { SolveStatistics } from '../api'

export default function Statistics({ statistics }: { statistics: SolveStatistics }) {
  const rows = [
    { label: 'Decisions', value: statistics.decisions },
    { label: 'Conflicts', value: statistics.conflicts },
    { label: 'Learned clauses', value: statistics.learned_clauses },
  ]

  return (
    <section aria-labelledby="statistics-title" className="mt-6 border-t border-divider pt-4">
      <h3 id="statistics-title" className="mb-2 font-semibold">Statistics</h3>
      <dl className="space-y-1">
        {rows.map(({ label, value }) => (
          <div key={label} className="flex items-baseline justify-between gap-4">
            <dt className="text-muted">{label}</dt>
            <dd className="font-mono tabular-nums">{value}</dd>
          </div>
        ))}
      </dl>
    </section>
  )
}
