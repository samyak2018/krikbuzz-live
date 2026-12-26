import {
  Trophy,
  Medal,
  RefreshCw,
  Users,
} from 'lucide-react'

import { useLeaderboard } from '../../hooks/usePredictions'
import { useAuthStore } from '../../store/authStore'

export default function Leaderboard({
  matchId,
}: {
  matchId: string
}) {
  const user = useAuthStore((state) => state.user)

  const {
    data,
    isPending,
    isFetching,
    isError,
    refetch,
  } = useLeaderboard(matchId)

  const entries = data?.leaderboard ?? []

  const myRank = entries.find(
    (entry) => entry.userId === user?.id
  )

  return (
    <section id="leaderboard" className="surface-card overflow-hidden">

      <div className="p-5">

        <div className="flex items-center justify-between gap-3">

          <div className="flex items-center gap-3">

            <Trophy
              size={28}
              className="text-amber-500"
            />

            <div>
              <h2 className="text-xl font-extrabold">
                Leaderboard
              </h2>

              <p className="text-muted text-xs">
                Top cricket predictors
              </p>
            </div>

          </div>

          <button
            onClick={() => void refetch()}
            disabled={isFetching}
            aria-label="Refresh leaderboard"
            className="text-secondary rounded-lg p-2"
          >
            <RefreshCw
              size={17}
              className={isFetching ? 'animate-spin' : ''}
            />
          </button>

        </div>

        {myRank && (

          <div className="mt-5 flex items-center justify-between rounded-xl bg-[var(--primary-soft)] p-4">

            <div>
              <p className="text-muted text-xs">
                Your Rank
              </p>

              <p className="brand-text text-2xl font-extrabold">
                #{myRank.rank}
              </p>
            </div>

            <div className="text-right">
              <p className="text-muted text-xs">
                Total Points
              </p>

              <p className="brand-text text-2xl font-extrabold">
                {myRank.points}
              </p>
            </div>

          </div>

        )}

      </div>

      {isPending ? (

        <div className="animate-pulse space-y-3 p-5">
          {[1, 2, 3].map((item) => (
            <div
              key={item}
              className="h-14 rounded-lg bg-[var(--border)]"
            />
          ))}
        </div>

      ) : isError && !data ? (

        <p className="p-6 text-center text-red-500">
          Unable to load leaderboard.
        </p>

      ) : entries.length === 0 ? (

        <div className="p-8 text-center">

          <Users
            size={32}
            className="text-muted mx-auto mb-3"
          />

          <p className="text-secondary">
            No scored predictions yet.
          </p>

        </div>

      ) : (

        <div className="overflow-x-auto">

          <table className="w-full min-w-[480px] text-sm">

            <thead className="text-secondary bg-[var(--surface-secondary)]">

              <tr>
                {[
                  'Rank',
                  'Player',
                  'Played',
                  'Exact',
                  'Points',
                ].map((heading) => (
                  <th
                    key={heading}
                    className="px-4 py-3 text-left"
                  >
                    {heading}
                  </th>
                ))}
              </tr>

            </thead>

            <tbody>

              {entries.map((entry) => (

                <tr
                  key={entry.userId}
                  className={`border-t border-[var(--border)] ${
                    entry.userId === user?.id
                      ? 'bg-[var(--primary-soft)]'
                      : ''
                  }`}
                >

                  <td className="px-4 py-4 font-bold">

                    <div className="flex items-center gap-2">

                      {entry.rank <= 3 && (
                        <Medal
                          size={20}
                          className={
                            entry.rank === 1
                              ? 'text-amber-500'
                              : entry.rank === 2
                                ? 'text-slate-400'
                                : 'text-orange-600'
                          }
                        />
                      )}

                      {entry.rank}

                    </div>

                  </td>

                  <td className="px-4 py-4">

                    <div className="flex items-center gap-3">

                      <div className="brand-text flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[var(--primary-soft)] font-bold">
                        {entry.name.slice(0, 2).toUpperCase()}
                      </div>

                      <div>
                        <p className="font-semibold">
                          {entry.name}
                        </p>

                        {entry.userId === user?.id && (
                          <p className="brand-text text-xs">
                            You
                          </p>
                        )}
                      </div>

                    </div>

                  </td>

                  <td className="px-4 py-4">
                    {entry.totalPredictions}
                  </td>

                  <td className="px-4 py-4">
                    {entry.correctPredictions}
                  </td>

                  <td className="brand-text px-4 py-4 text-lg font-extrabold">
                    {entry.points}
                  </td>

                </tr>

              ))}

            </tbody>

          </table>

        </div>

      )}

      <div className="text-muted border-t border-[var(--border)] p-4 text-xs">
        {isError && data
          ? 'Update failed. Showing last available rankings.'
          : 'Rankings update automatically every 10 seconds.'}
      </div>

    </section>
  )
}