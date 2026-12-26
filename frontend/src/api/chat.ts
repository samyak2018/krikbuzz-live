import { api } from './client'

import type {
  ChatMessage,
  ChatHistoryResponse,
  ChatRequest,
} from '../types/chat'

export async function getChatHistory(
  matchId: string
): Promise<ChatMessage[]> {
  const response = await api.get<ChatHistoryResponse>(
    `/api/matches/${matchId}/chat`,
    {
      params: { limit: 100 },
    }
  )

  return response.data.messages
}

export async function sendChatMessage(
  matchId: string,
  payload: ChatRequest
): Promise<ChatMessage> {
  const response = await api.post<ChatMessage>(
    `/api/matches/${matchId}/chat`,
    payload
  )

  return response.data
}