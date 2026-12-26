export interface ChatMessage {
  id: number
  matchId: string
  userId: string
  name: string
  text: string
  createdAt: string
}

export interface ChatHistoryResponse {
  matchId: string
  messages: ChatMessage[]
}

export interface ChatRequest {
  text: string
}

export interface ChatEvent extends ChatMessage {
  type: 'chat'
}