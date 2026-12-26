export interface BattingStatistics {
  playerId: number
  playerName: string
  runs: number
  ballsFaced: number
  fours: number
  sixes: number
  strikeRate: number | null
}

export interface BowlingStatistics {
  playerId: number
  playerName: string
  legalBalls: number
  overs: string
  runsConceded: number
  wickets: number
  wideDeliveries: number
  noBallDeliveries: number
  economy: number | null
}

export interface ChaseAnalysis {
  target: number
  runsRequired: number
  ballsRemaining: number
  wicketsRemaining: number
  requiredRunRate: number | null
  targetAchieved: boolean
  inningsCompleted: boolean
}

export interface InningsScorecard {
  innings: number
  battingTeam: string
  bowlingTeam: string
  totalRuns: number
  wickets: number
  legalBalls: number
  overs: string
  extras: number
  runRate: number
  isCompleted: boolean
  battingStatistics: BattingStatistics[]
  bowlingStatistics: BowlingStatistics[]
  chase: ChaseAnalysis | null
}

export interface MatchScorecard {
  matchId: string
  title: string
  venue: string | null
  format: string
  status: string
  cycle: number
  lastSeq: number
  oversPerInnings: number
  teamA: string
  teamB: string
  currentInnings: number | null
  innings: InningsScorecard[]
}