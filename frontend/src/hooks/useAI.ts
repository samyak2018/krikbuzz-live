import {
  useMutation,
  useQuery,
} from '@tanstack/react-query'

import {
  askMatch,
  getInningsSummaries,
} from '../api/ai'

export function useAskMatch(matchId: string) {
  return useMutation({
    mutationFn: (question: string) =>
      askMatch(matchId, { question }),

    retry: false,
  })
}

export function useInningsSummaries(
  matchId: string,
  cycle?: number
) {
  return useQuery({
    queryKey: [
      'innings-summaries',
      matchId,
      cycle,
    ],

    queryFn: () =>
      getInningsSummaries(matchId, cycle),

    enabled: Boolean(matchId),

    staleTime: 10000,

    refetchInterval: 15000,

    refetchIntervalInBackground: false,

    retry: 1,
  })
}