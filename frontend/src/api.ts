export type Heuristic = 'first' | 'vsids'

export interface SolveRequest {
  gamma: string[]
  conclusion: string
  heuristic?: Heuristic
}

export interface SolveStatistics {
  decisions: number
  conflicts: number
  learned_clauses: number
}

export interface SolveResponse {
  status: 'SAT' | 'UNSAT'
  entails: boolean
  counterexample: Record<string, boolean> | null
  statistics: SolveStatistics
}

export async function solveProblem(problem: SolveRequest): Promise<SolveResponse> {
  const response = await fetch('/api/solve', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(problem),
  })

  if (!response.ok) {
    const body: unknown = await response.json().catch(() => undefined)
    const detail = getErrorDetail(body)
    throw new Error(detail || `Solve request failed (HTTP ${response.status}).`)
  }

  return response.json() as Promise<SolveResponse>
}

function getErrorDetail(body: unknown): string | undefined {
  if (typeof body !== 'object' || body === null || !('detail' in body)) {
    return undefined
  }

  const { detail } = body
  if (typeof detail === 'string') {
    return detail
  }
  if (Array.isArray(detail)) {
    return detail
      .flatMap((issue: unknown) => {
        if (
          typeof issue !== 'object' ||
          issue === null ||
          !('msg' in issue) ||
          typeof issue.msg !== 'string'
        ) {
          return []
        }

        const location = 'loc' in issue && Array.isArray(issue.loc) ? issue.loc.join('.') : ''
        return [location ? `${location}: ${issue.msg}` : issue.msg]
      })
      .join('\n')
  }
}
