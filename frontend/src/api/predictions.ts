import { api } from './client'

import type {
  PredictionRequest,
  PredictionResponse,
  PredictionAvailability,
  LeaderboardResponse,
} from '../types/prediction'

export async function submitPrediction(
  matchId: string,
  payload: PredictionRequest
): Promise<PredictionResponse> {
  const response = await api.post<PredictionResponse>(
    `/api/matches/${matchId}/predictions`,
    payload
  )

  return response.data
}

export async function getLeaderboard(
  matchId: string
): Promise<LeaderboardResponse> {
  const response = await api.get<LeaderboardResponse>(
    `/api/matches/${matchId}/leaderboard`
  )

  return response.data
}

export async function getPredictionAvailability(
  matchId: string
): Promise<PredictionAvailability> {
  const response = await api.get<PredictionAvailability>(
    `/api/matches/${matchId}/predictions/availability`
  )

  return response.data
}

export async function getMyPredictions(
  matchId: string
): Promise<PredictionResponse[]> {
  const response = await api.get<PredictionResponse[]>(
    `/api/matches/${matchId}/predictions/me`
  )

  return response.data
}