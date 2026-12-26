import { api } from './client'

import type {
  AskRequest,
  AskResponse,
  InningsSummary,
  InningsSummariesResponse,
} from '../types/ai'

export async function askMatch(
  matchId: string,
  payload: AskRequest
): Promise<AskResponse> {
  const response = await api.post<AskResponse>(
    `/api/matches/${matchId}/ask`,
    payload,
    {
      timeout: 60000,
    }
  )

  return response.data
}

export async function getInningsSummaries(
  matchId: string,
  cycle?: number
): Promise<InningsSummary[]> {
  const response =
    await api.get<InningsSummariesResponse>(
      `/api/matches/${matchId}/summaries`,
      {
        params: {
          cycle,
          limit: 10,
        },
      }
    )

  return response.data.summaries
}