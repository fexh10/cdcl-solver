export type Heuristic = 'first' | 'vsids'

export interface SolveRequest {
  gamma: string[]
  conclusion: string
  heuristic?: Heuristic
  trace?: boolean
  show_cnf?: boolean
}

export interface SolveStatistics {
  decisions: number
  conflicts: number
  learned_clauses: number
}

export interface TraceEvent {
  kind:
    | 'initial_propagation'
    | 'decision_level'
    | 'decision'
    | 'propagation'
    | 'conflict'
    | 'resolution'
    | 'first_uip'
    | 'learned_clause'
    | 'backjump'
    | 'asserting'
    | 'outcome'
  level: number
  literal: number | null
  clause: number[]
  pivot: number | null
  target_level: number | null
  satisfiable: boolean | null
}

export interface CNFEncoding {
  clauses: number[][]
  variables: Record<string, string>
  auxiliary_definitions: Record<string, string>
}

export interface SolveResponse {
  status: 'SAT' | 'UNSAT'
  entails: boolean
  counterexample: Record<string, boolean> | null
  statistics: SolveStatistics
  trace: TraceEvent[] | null
  trace_variables: Record<string, string> | null
  trace_truncated: boolean
  cnf?: CNFEncoding | null
}

export async function solveProblem(problem: SolveRequest): Promise<SolveResponse> {
  const response = await fetch('/api/solve', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(problem),
  })

  if (response.status === 504) {
    throw new Error('The solver exceeded the execution time limit.\nNo SAT or UNSAT result could be determined.')
  }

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
