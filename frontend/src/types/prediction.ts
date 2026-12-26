export type PredictionBucket = '0-5' | '6-10' | '11+'

export interface PredictionRequest {
  innings: number
  over: number
  bucket: PredictionBucket
}

export interface PredictionResponse {
  id: number
  matchId: string
  innings: number
  over: number
  cycle: number
  bucket: PredictionBucket
  status: 'pending' | 'scored' | 'cancelled'
  actualBucket: PredictionBucket | null
  points: number | null
  createdAt: string
}

export interface LeaderboardEntry {
  rank: number
  userId: string
  name: string
  points: number
  totalPredictions: number
  correctPredictions: number
}

export interface LeaderboardResponse {
  matchId: string
  leaderboard: LeaderboardEntry[]
}

export interface PredictionAvailability {
  matchId: string
  cycle: number
  innings: number | null
  over: number | null
  isOpen: boolean
}