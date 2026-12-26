import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import {
  getChatHistory,
  sendChatMessage,
} from '../api/chat'

import type { ChatMessage } from '../types/chat'

export function mergeChatMessages(
  previous: ChatMessage[],
  incoming: ChatMessage[]
): ChatMessage[] {
  const messages = new Map<number, ChatMessage>()

  for (const message of [...previous, ...incoming]) {
    messages.set(message.id, message)
  }

  return [...messages.values()]
    .sort((a, b) => a.id - b.id)
    .slice(-100)
}

export function useChat(matchId: string) {
  const queryClient = useQueryClient()

  const history = useQuery({
    queryKey: ['chat', matchId],

    queryFn: async () => {
      const messages = await getChatHistory(matchId)

      const existing =
        queryClient.getQueryData<ChatMessage[]>([
          'chat',
          matchId,
        ]) ?? []

      return mergeChatMessages(existing, messages)
    },

    enabled: Boolean(matchId),
    staleTime: 10000,
    refetchInterval: 15000,
  })

  const sendMessage = useMutation({
    mutationFn: (text: string) =>
      sendChatMessage(matchId, { text }),

    onSuccess: (message) => {
      queryClient.setQueryData<ChatMessage[]>(
        ['chat', matchId],

        (previous = []) =>
          mergeChatMessages(previous, [message])
      )
    },
  })

  return {
    messages: history.data ?? [],
    isLoading: history.isPending,
    isError: history.isError,
    refetch: history.refetch,
    sendMessage,
  }
}