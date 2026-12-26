export interface AskRequest {
  question: string
}

export interface AskResponse {
  answer: string
}

export interface AIConversation {
  id: string
  question: string
  answer: string
  createdAt: string
}

export interface InningsSummary {
  id: number
  matchId: string
  inningsId: number
  cycle: number
  innings: number
  totalRuns: number
  wickets: number
  highlights: string[]
  status: 'generated' | 'failed'
  modelName: string | null
  generatedAt: string | null
}

export interface InningsSummariesResponse {
  matchId: string
  summaries: InningsSummary[]
}