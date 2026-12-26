import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'

import { getMatchBalls } from '../api/matches'

import type {
  Ball,
  Match,
  CommentaryEvent,
  ConnectionStatus,
} from '../types/cricket'

import type {
  ChatEvent,
  ChatMessage,
} from '../types/chat'

import { mergeChatMessages } from './useChat'


export function useLiveMatch(
  matchId: string,
  initialSeq: number
) {
  const queryClient = useQueryClient()

  const [balls, setBalls] = useState<Ball[]>([])

  const [status, setStatus] =
    useState<ConnectionStatus>('connecting')


  useEffect(() => {
    let socket: WebSocket | null = null
    let stopped = false
    let lastSeq = initialSeq
    let attempts = 0

    let reconnectTimer:
      | ReturnType<typeof setTimeout>
      | undefined

    const commentaryCache =
      new Map<number, CommentaryEvent>()


    // ================================================
    // MERGE BALLS AND COMMENTARY
    // ================================================

    function mergeBalls(incoming: Ball[]) {
      setBalls((previous) => {
        const merged = new Map(
          previous.map((ball) => [ball.seq, ball])
        )

        for (const ball of incoming) {
          const existing = merged.get(ball.seq)

          const cached = commentaryCache.get(ball.seq)

          const existingFinal =
            existing?.commentaryStatus === 'generated' ||
            existing?.commentaryStatus === 'fallback' ||
            existing?.commentaryStatus === 'failed'

          const incomingPending =
            !ball.commentaryStatus ||
            ball.commentaryStatus === 'pending'

          const preserveExisting =
            existingFinal && incomingPending

          merged.set(ball.seq, {
            ...existing,
            ...ball,

            commentary:
              cached?.commentary ??
              (preserveExisting
                ? existing?.commentary
                : ball.commentary ?? existing?.commentary),

            commentaryStatus:
              cached?.commentaryStatus ??
              (preserveExisting
                ? existing?.commentaryStatus
                : ball.commentaryStatus ??
                  existing?.commentaryStatus),
          })
        }

        return [...merged.values()]
          .sort((a, b) => a.seq - b.seq)
          .slice(-150)
      })
    }


    // ================================================
    // UPDATE LIVE SCORE
    // ================================================

    function updateScore(ball: Ball) {
      const current = queryClient.getQueryData<Match>(
        ['match', matchId]
      )

      if (!current || ball.seq <= current.lastSeq) {
        return
      }

      const innings = current.currentInnings

      if (
        !innings ||
        current.cycle !== ball.cycle ||
        innings.innings !== ball.innings ||
        ball.inningsCompleted ||
        ball.seq !== current.lastSeq + 1
      ) {
        void queryClient.invalidateQueries({
          queryKey: ['match', matchId],
        })

        return
      }

      queryClient.setQueryData<Match>(
        ['match', matchId],
        {
          ...current,
          lastSeq: ball.seq,
          cycle: ball.cycle,

          currentInnings: {
            ...innings,
            totalRuns: ball.totalRuns,
            wickets: ball.wickets,
            legalBalls: ball.legalBalls,
            extras: innings.extras + ball.runsExtras,
            overs: ball.overs,
            runRate: ball.runRate,
            target: ball.target,
            isCompleted: ball.inningsCompleted,
          },
        }
      )
    }


    // ================================================
    // REFRESH BALL HISTORY
    // ================================================

    function refreshHistory() {
      void getMatchBalls(
        matchId,
        Math.max(0, lastSeq - 150)
      )
        .then((history) => {
          if (!stopped) {
            mergeBalls(history)
          }
        })
        .catch(console.error)
    }


    // ================================================
    // WEBSOCKET CONNECTION
    // ================================================

    function connect() {
      if (stopped) return

      setStatus(
        attempts === 0
          ? 'connecting'
          : 'reconnecting'
      )

      const baseUrl =
        import.meta.env.VITE_WS_URL ||
        'ws://127.0.0.1:8000/ws'

      const url = new URL(baseUrl)

      url.searchParams.set('matchId', matchId)
      url.searchParams.set('since', String(lastSeq))

      socket = new WebSocket(url.toString())


      // ==============================================
      // CONNECTED
      // ==============================================

      socket.onopen = () => {
        if (stopped) return

        attempts = 0
        setStatus('connected')

        // Recover commentary updates missed
        // while the WebSocket was disconnected.
        refreshHistory()

        void queryClient.invalidateQueries({
          queryKey: ['chat', matchId],
        })

        void queryClient.invalidateQueries({
          queryKey: ['leaderboard', matchId],
        })

        void queryClient.invalidateQueries({
          queryKey: ['my-predictions', matchId],
        })

        void queryClient.invalidateQueries({
          queryKey: ['innings-summaries', matchId],
        })
      }


      // ==============================================
      // HANDLE WEBSOCKET EVENTS
      // ==============================================

      socket.onmessage = (event) => {
        if (stopped) return

        try {
          const message = JSON.parse(event.data)

          if (message.matchId !== matchId) return


          // Innings summary

          if (message.type === 'innings_summary') {
            void queryClient.invalidateQueries({
              queryKey: ['innings-summaries', matchId],
            })

            return
          }


          // Fan chat

          if (message.type === 'chat') {
            const chat = message as ChatEvent

            queryClient.setQueryData<ChatMessage[]>(
              ['chat', matchId],
              (previous = []) =>
                mergeChatMessages(previous, [chat])
            )

            return
          }


          // Leaderboard

          if (message.type === 'leaderboard') {
            void queryClient.invalidateQueries({
              queryKey: ['leaderboard', matchId],
            })

            void queryClient.invalidateQueries({
              queryKey: ['my-predictions', matchId],
            })

            return
          }


          // Ball delivery

          if (message.type === 'ball') {
            const ball = message as Ball

            if (ball.seq <= lastSeq) return

            if (ball.seq !== lastSeq + 1) {
              socket?.close()
              return
            }

            lastSeq = ball.seq

            mergeBalls([ball])
            updateScore(ball)

            return
          }


          // AI commentary enhancement

          if (message.type === 'commentary') {
            const update = message as CommentaryEvent

            commentaryCache.set(
              update.ballSeq,
              update
            )

            if (commentaryCache.size > 300) {
              const oldest =
                commentaryCache.keys().next().value

              if (oldest !== undefined) {
                commentaryCache.delete(oldest)
              }
            }

            setBalls((previous) =>
              previous.map((ball) =>
                ball.seq === update.ballSeq
                  ? {
                      ...ball,
                      commentary: update.commentary,
                      commentaryStatus:
                        update.commentaryStatus,
                    }
                  : ball
              )
            )

            return
          }

        } catch (error) {
          console.error(
            'WebSocket event error',
            error
          )
        }
      }


      // ==============================================
      // ERROR HANDLING
      // ==============================================

      socket.onerror = () => {
        socket?.close()
      }


      // ==============================================
      // AUTOMATIC RECONNECTION
      // ==============================================

      socket.onclose = () => {
        if (stopped) return

        attempts += 1

        setStatus('reconnecting')

        const delay = Math.min(
          1000 * 2 ** (attempts - 1),
          15000
        )

        reconnectTimer = setTimeout(
          connect,
          delay
        )
      }
    }


    if (!matchId) return

    setBalls([])

    connect()


    // ================================================
    // CLEANUP
    // ================================================

    return () => {
      stopped = true

      clearTimeout(reconnectTimer)

      commentaryCache.clear()

      if (socket) {
        socket.onclose = null
        socket.close()
      }
    }

  }, [matchId, initialSeq, queryClient])


  return {
    balls,
    status,
    latestBall: balls.at(-1),
  }
}