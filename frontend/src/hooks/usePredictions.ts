import {
  useMutation,
  useQuery,
  useQueryClient,
} from '@tanstack/react-query'

import {
  submitPrediction,
  getLeaderboard,
  getPredictionAvailability,
  getMyPredictions,
} from '../api/predictions'

import { useAuthStore } from '../store/authStore'

import type {
  PredictionRequest,
} from '../types/prediction'

export function usePredictionAvailability(
  matchId: string
) {
  return useQuery({
    queryKey: ['prediction-availability', matchId],
    queryFn: () => getPredictionAvailability(matchId),
    enabled: Boolean(matchId),
    refetchInterval: 3000,
    refetchIntervalInBackground: false,
    staleTime: 1000,
    retry: 1,
  })
}

export function useMyPredictions(matchId: string) {
  const user = useAuthStore((state) => state.user)
  const token = useAuthStore((state) => state.token)

  return useQuery({
    queryKey: ['my-predictions', matchId, user?.id],
    queryFn: () => getMyPredictions(matchId),
    enabled: Boolean(matchId && user && token),
    refetchInterval: 5000,
    refetchIntervalInBackground: false,
    retry: false,
  })
}

export function useSubmitPrediction(matchId: string) {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (payload: PredictionRequest) =>
      submitPrediction(matchId, payload),

    retry: false,

    onSettled: () => {
      void queryClient.invalidateQueries({
        queryKey: ['my-predictions', matchId],
      })

      void queryClient.invalidateQueries({
        queryKey: ['prediction-availability', matchId],
      })

      void queryClient.invalidateQueries({
        queryKey: ['leaderboard', matchId],
      })
    },
  })
}

export function useLeaderboard(matchId: string) {
  return useQuery({
    queryKey: ['leaderboard', matchId],
    queryFn: () => getLeaderboard(matchId),
    enabled: Boolean(matchId),
    staleTime: 5000,
    refetchInterval: 10000,
    refetchIntervalInBackground: false,
    retry: 1,
  })
}