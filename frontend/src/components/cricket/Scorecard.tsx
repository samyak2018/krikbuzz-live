
import { useState } from 'react'

import {
  ChevronDown,
  RefreshCw,
  AlertCircle,
  Activity,
} from 'lucide-react'

import { useScorecard } from '../../hooks/useScorecard'
import { useOnlineStatus } from '../../hooks/useOnlineStatus'

import type {
  InningsScorecard,
} from '../../types/scorecard'


function formatRate(value: number | null) {
  return value === null ? '—' : value.toFixed(2)
}


// =====================================================
// INNINGS PANEL
// =====================================================

function InningsPanel({
  innings,
  expanded,
  onToggle,
}: {
  innings: InningsScorecard
  expanded: boolean
  onToggle: () => void
}) {

  return (
    <section className="surface-card min-w-0 overflow-hidden">

      <button
        type="button"
        aria-expanded={expanded}
        onClick={onToggle}
        className="flex w-full items-center justify-between gap-3 bg-[var(--primary-soft)] px-4 py-4 text-left"
      >
        <div className="min-w-0">

          <h3 className="brand-text font-bold">
            {innings.battingTeam} Innings
          </h3>

          <p className="text-muted mt-1 text-xs">
            Innings {innings.innings}
            {' · '}
            {innings.isCompleted
              ? 'Completed'
              : 'Batting'}
          </p>

        </div>

        <div className="flex shrink-0 items-center gap-3">

          <div className="text-right">

            <p className="text-lg font-extrabold">
              {innings.totalRuns}/{innings.wickets}
            </p>

            <p className="text-muted text-xs">
              {innings.overs} overs
            </p>

          </div>

          <ChevronDown
            size={18}
            className={`transition-transform ${
              expanded ? 'rotate-180' : ''
            }`}
          />

        </div>

      </button>

      {expanded && (
        <div>

          {/* Batting table */}

          <div className="overflow-x-auto">

            <table className="w-full min-w-[480px] text-sm">

              <thead className="text-secondary bg-[var(--surface-secondary)]">

                <tr>

                  <th className="px-4 py-3 text-left">
                    Batter
                  </th>

                  {['R', 'B', '4s', '6s', 'SR'].map(
                    (heading) => (
                      <th
                        key={heading}
                        className="px-3 py-3 text-right"
                      >
                        {heading}
                      </th>
                    )
                  )}

                </tr>

              </thead>

              <tbody>

                {innings.battingStatistics.map(
                  (player) => (

                    <tr
                      key={player.playerId}
                      className="border-b border-[var(--border)] hover:bg-[var(--surface-secondary)]"
                    >

                      <td className="brand-text px-4 py-4 font-semibold">
                        {player.playerName}
                      </td>

                      <td className="px-3 py-4 text-right font-bold tabular-nums">
                        {player.runs}
                      </td>

                      <td className="px-3 py-4 text-right tabular-nums">
                        {player.ballsFaced}
                      </td>

                      <td className="px-3 py-4 text-right">
                        {player.fours}
                      </td>

                      <td className="px-3 py-4 text-right">
                        {player.sixes}
                      </td>

                      <td className="px-3 py-4 text-right tabular-nums">
                        {formatRate(player.strikeRate)}
                      </td>

                    </tr>

                  )
                )}

                {innings.battingStatistics.length === 0 && (

                  <tr>

                    <td
                      colSpan={6}
                      className="text-muted p-5 text-center"
                    >
                      Waiting for the first delivery.
                    </td>

                  </tr>

                )}

              </tbody>

            </table>

          </div>

          {/* Extras and innings total */}

          <div className="space-y-3 border-b border-[var(--border)] px-4 py-4">

            <div className="flex justify-between text-sm">

              <span className="text-secondary">
                Extras
              </span>

              <span className="font-semibold">
                {innings.extras}
              </span>

            </div>

            <div className="flex items-center justify-between gap-3">

              <div>

                <p className="font-bold">
                  Total
                </p>

                <p className="text-muted mt-1 text-xs">
                  Run rate: {innings.runRate.toFixed(2)}
                </p>

              </div>

              <div className="text-right">

                <p className="text-lg font-extrabold">
                  {innings.totalRuns}/{innings.wickets}
                </p>

                <p className="text-muted text-xs">
                  {innings.overs} overs
                </p>

              </div>

            </div>

          </div>

          {/* Bowling table */}

          <div className="overflow-x-auto">

            <table className="w-full min-w-[480px] text-sm">

              <thead className="text-secondary bg-[var(--surface-secondary)]">

                <tr>

                  <th className="px-4 py-3 text-left">
                    Bowler
                  </th>

                  {['O', 'R', 'W', 'WD', 'NB', 'ECO'].map(
                    (heading) => (

                      <th
                        key={heading}
                        className="px-3 py-3 text-right"
                      >
                        {heading}
                      </th>

                    )
                  )}

                </tr>

              </thead>

              <tbody>

                {innings.bowlingStatistics.map(
                  (player) => (

                    <tr
                      key={player.playerId}
                      className="border-b border-[var(--border)] hover:bg-[var(--surface-secondary)]"
                    >

                      <td className="brand-text px-4 py-4 font-semibold">
                        {player.playerName}
                      </td>

                      <td className="px-3 py-4 text-right">
                        {player.overs}
                      </td>

                      <td className="px-3 py-4 text-right">
                        {player.runsConceded}
                      </td>

                      <td className="px-3 py-4 text-right font-bold">
                        {player.wickets}
                      </td>

                      <td className="px-3 py-4 text-right">
                        {player.wideDeliveries}
                      </td>

                      <td className="px-3 py-4 text-right">
                        {player.noBallDeliveries}
                      </td>

                      <td className="px-3 py-4 text-right">
                        {formatRate(player.economy)}
                      </td>

                    </tr>

                  )
                )}

                {innings.bowlingStatistics.length === 0 && (

                  <tr>

                    <td
                      colSpan={7}
                      className="text-muted p-5 text-center"
                    >
                      Bowling statistics unavailable.
                    </td>

                  </tr>

                )}

              </tbody>

            </table>

          </div>

          {/* Chase analysis */}

          {innings.chase && (

            <div className="border-t border-[var(--border)] p-4">

              <p className="mb-3 font-bold">
                Chase Analysis
              </p>

              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">

                {[
                  ['Target', innings.chase.target],
                  ['Runs required', innings.chase.runsRequired],
                  ['Balls left', innings.chase.ballsRemaining],
                  [
                    'Required RR',
                    formatRate(
                      innings.chase.requiredRunRate
                    ),
                  ],
                ].map(([label, value]) => (

                  <div
                    key={label}
                    className="rounded-lg bg-[var(--surface-secondary)] p-3 text-center"
                  >

                    <p className="text-muted text-xs">
                      {label}
                    </p>

                    <p className="mt-1 text-lg font-bold">
                      {value}
                    </p>

                  </div>

                ))}

              </div>

            </div>

          )}

        </div>
      )}

    </section>
  )
}


// =====================================================
// MAIN SCORECARD COMPONENT
// =====================================================

export default function Scorecard({
  matchId,
}: {
  matchId: string
}) {

  // Detect online and offline status.
  const isOnline = useOnlineStatus()

  const {
    data,
    isPending,
    isFetching,
    isError,
    dataUpdatedAt,
    refetch,
  } = useScorecard(matchId)

  const [selection, setSelection] = useState<{
    cycle: number
    innings: number | null
  } | null>(null)

  // =====================================================
  // LOADING STATE
  // =====================================================

  if (isPending) {
    return (
      <div className="surface-card animate-pulse space-y-4 p-5">

        {[1, 2, 3, 4, 5].map((item) => (

          <div
            key={item}
            className="h-12 rounded bg-[var(--border)]"
          />

        ))}

      </div>
    )
  }

  // =====================================================
  // ERROR STATE
  // =====================================================

  if (!data) {
    return (
      <div className="surface-card p-6 text-center">

        <AlertCircle
          size={30}
          className="mx-auto mb-3 text-red-500"
        />

        <h3 className="font-bold">
          Unable to load scorecard
        </h3>

        <button
          onClick={() => void refetch()}
          disabled={!isOnline}
          className="primary-button mt-4"
        >
          Try again
        </button>

      </div>
    )
  }

  // =====================================================
  // INNINGS SELECTION
  // =====================================================

  const expandedInnings =
    selection?.cycle === data.cycle
      ? selection.innings
      : data.currentInnings

  // =====================================================
  // SCORECARD UI
  // =====================================================

  return (
    <div className="min-w-0 space-y-4">

      <div className="surface-card flex flex-wrap items-center justify-between gap-3 p-4">

        <div className="flex items-center gap-2">

          <Activity
            size={19}
            className="brand-text"
          />

          <h2 className="font-bold">
            Match Scorecard
          </h2>

        </div>

        {/* Online-aware refresh button */}

        <button
          onClick={() => void refetch()}
          disabled={isFetching || !isOnline}
          className="text-secondary flex items-center gap-2 text-xs"
        >

          <RefreshCw
            size={14}
            className={
              isFetching ? 'animate-spin' : ''
            }
          />

          {!isOnline
            ? 'Offline'
            : isFetching
              ? 'Updating...'
              : 'Refresh'}

        </button>

      </div>

      {/* Cached data warning */}

      {isError && (

        <p className="rounded-md bg-amber-500/10 p-3 text-sm text-amber-600">
          Update failed. Showing the last available scorecard.
        </p>

      )}

      {/* Innings panels */}

      {data.innings.map((innings) => (

        <InningsPanel
          key={`${data.cycle}-${innings.innings}`}
          innings={innings}
          expanded={
            expandedInnings === innings.innings
          }
          onToggle={() =>
            setSelection({
              cycle: data.cycle,
              innings:
                expandedInnings === innings.innings
                  ? null
                  : innings.innings,
            })
          }
        />

      ))}

      {/* Empty scorecard */}

      {data.innings.length === 0 && (

        <div className="surface-card p-5 text-center text-sm">
          Waiting for the match to begin.
        </div>

      )}

      {/* Synchronization information */}

      <p className="text-muted px-1 text-xs">

        Match cycle {data.cycle}
        {' | '}
        Sequence #{data.lastSeq}
        {' | '}
        Last synchronized:{' '}
        {new Date(dataUpdatedAt).toLocaleString()}

      </p>

    </div>
  )
}
