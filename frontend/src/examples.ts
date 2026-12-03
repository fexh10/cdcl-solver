import conflictLearning from '../../examples/conflict_learning.json'
import constants from '../../examples/constants.json'
import contradiction from '../../examples/contradiction.json'
import counterexample from '../../examples/counterexample.json'
import implicationChains from '../../examples/implication_chains.json'
import modusPonens from '../../examples/modus_ponens.json'
import nonChronologicalBackjumping from '../../examples/non_chronological_backjumping.json'
import tautology from '../../examples/tautology.json'
import type { SolveRequest, SolveResponse } from './api'

export type ProblemFormulas = Pick<SolveRequest, 'gamma' | 'conclusion'>

interface ProblemExample {
  name: string
  expectedOutcome: SolveResponse['status']
  problem: ProblemFormulas
}

export const problemExamples: readonly ProblemExample[] = [
  { name: 'Modus ponens', expectedOutcome: 'UNSAT', problem: modusPonens },
  { name: 'Simple counterexample', expectedOutcome: 'SAT', problem: counterexample },
  { name: 'Tautology', expectedOutcome: 'UNSAT', problem: tautology },
  { name: 'Logical constants', expectedOutcome: 'SAT', problem: constants },
  { name: 'Conflict learning', expectedOutcome: 'SAT', problem: conflictLearning },
  { name: 'Unsatisfiable premises', expectedOutcome: 'UNSAT', problem: contradiction },
  { name: 'Implication chains', expectedOutcome: 'SAT', problem: implicationChains },
  { name: 'Non-chronological backjumping', expectedOutcome: 'UNSAT', problem: nonChronologicalBackjumping },
]
