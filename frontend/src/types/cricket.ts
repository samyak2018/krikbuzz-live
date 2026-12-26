export interface Team {
  id: number
  name: string
  shortName: string
  logoUrl: string | null
}

export interface Innings {
  innings: number
  battingTeamId: number
  bowlingTeamId: number
  totalRuns: number
  wickets: number
  legalBalls: number
  extras: number
  overs: string
  runRate: number
  target: number | null
  isCompleted: boolean
}

export interface Match {
  id: string
  title: string
  venue: string | null
  format: string
  status: 'scheduled' | 'live' | 'completed'
  teamA: Team
  teamB: Team
  oversPerInnings: number
  lastSeq: number
  cycle: number
  isDemo: boolean
  currentInnings: Innings | null
}

export interface MatchListResponse {
  matches: Match[]
}

export type CommentaryStatus =
  | 'pending'
  | 'generated'
  | 'fallback'
  | 'failed'

export interface Ball {
  type: 'ball'
  matchId: string
  seq: number
  cycle: number
  innings: number
  over: number
  delivery: number
  batterId: number
  nonStrikerId: number
  bowlerId: number
  runs: number
  runsBatter: number
  runsExtras: number
  extraType: string
  isLegal: boolean
  isWicket: boolean
  freeHit: boolean
  totalRuns: number
  wickets: number
  legalBalls: number
  overs: string
  runRate: number
  target: number | null
  battingTeamId: number
  bowlingTeamId: number
  overCompleted: boolean
  inningsCompleted: boolean
  matchCompleted: boolean
  timestamp: string
 commentary?: string | null
commentaryStatus?: CommentaryStatus
publishedAt?: number
}

export interface BallHistoryResponse {
  balls: Ball[]
}

export interface CommentaryEvent {
  type: 'commentary'
  matchId: string
  ballSeq: number
  cycle: number
  innings: number
  commentary: string
 commentaryStatus: CommentaryStatus
}

export type ConnectionStatus =
  | 'connecting'
  | 'connected'
  | 'reconnecting'
  | 'disconnected'