import { useQuery } from '@tanstack/react-query'
import { getMatches, getMatch } from '../api/matches'

export function useMatches() {
  return useQuery({
    queryKey: ['matches'],
    queryFn: getMatches,
  })
}

export function useMatch(matchId: string) {
  return useQuery({
    queryKey: ['match', matchId],
    queryFn: () => getMatch(matchId),
    enabled: Boolean(matchId),
  })
}