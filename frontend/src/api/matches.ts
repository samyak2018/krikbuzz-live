import { api } from './client'

import type {
  Match,
  MatchListResponse,
  Ball,
  BallHistoryResponse,
} from '../types/cricket'

export async function getMatches(): Promise<Match[]> {
  const response = await api.get<MatchListResponse>(
    '/api/matches'
  )

  return response.data.matches
}

export async function getMatch(
  matchId: string
): Promise<Match> {
  const response = await api.get<Match>(
    `/api/matches/${matchId}`
  )

  return response.data
}

export async function getMatchBalls(
  matchId: string,
  since = 0
): Promise<Ball[]> {
  const response = await api.get<BallHistoryResponse>(
    `/api/matches/${matchId}/balls`,
    {
      params: { since },
    }
  )

  return response.data.balls
}