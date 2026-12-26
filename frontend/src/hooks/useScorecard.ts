import { useQuery } from '@tanstack/react-query'
import { getScorecard } from '../api/scorecard'

export function useScorecard(matchId: string) {
  return useQuery({
    queryKey: ['scorecard', matchId],

    queryFn: () => getScorecard(matchId),

    enabled: Boolean(matchId),

    staleTime: 5000,

    refetchInterval: 10000,

    refetchIntervalInBackground: false,

    refetchOnWindowFocus: true,

    retry: 1,
  })
}