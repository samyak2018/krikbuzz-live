import { api } from './client'
import type { MatchScorecard } from '../types/scorecard'

export async function getScorecard(
  matchId: string
): Promise<MatchScorecard> {
  const response = await api.get<MatchScorecard>(
    `/api/matches/${matchId}/scorecard`
  )

  return response.data
}