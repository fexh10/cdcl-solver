export default function Counterexample({ assignment }: { assignment: Record<string, boolean> }) {
  const entries = Object.entries(assignment).sort(([left], [right]) => left.localeCompare(right, 'en'))

  return (
    <section aria-labelledby="counterexample-title" className="mt-6 border-t border-divider pt-4">
      <h3 id="counterexample-title" className="mb-2 font-semibold">Counterexample</h3>
      {entries.length === 0 ? (
        <p className="text-muted">No propositional variables are present.</p>
      ) : (
        <table aria-labelledby="counterexample-title" className="w-full table-fixed text-left">
          <thead className="border-b border-divider text-xs text-muted">
            <tr>
              <th scope="col" className="py-2 pr-3 font-medium">Variable</th>
              <th scope="col" className="w-20 py-2 text-right font-medium">Value</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-divider font-mono">
            {entries.map(([variable, value]) => (
              <tr key={variable}>
                <th scope="row" className="py-1.5 pr-3 font-normal wrap-anywhere">{variable}</th>
                <td className="py-1.5 text-right">{value ? 'True' : 'False'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  )
}
