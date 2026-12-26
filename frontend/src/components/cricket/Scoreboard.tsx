import {
  MapPin,
  Radio,
  Clock3,
  Activity,
} from 'lucide-react'

import type { Match, Team } from '../../types/cricket'
import TeamFlag from './TeamFlag'
import { useOnlineStatus } from '../../hooks/useOnlineStatus'

interface Props {
  match: Match
}

export default function Scoreboard({ match }: Props) {
  const innings = match.currentInnings
  const isOnline = useOnlineStatus()

  const totalBalls = match.oversPerInnings * 6

  const remainingBalls = Math.max(
    0,
    totalBalls - (innings?.legalBalls ?? 0)
  )

  const progress = Math.min(
    100,
    ((innings?.legalBalls ?? 0) / totalBalls) * 100
  )

  const battingTeam =
    innings?.battingTeamId === match.teamA.id
      ? match.teamA
      : match.teamB

  function renderTeam(team: Team) {
    const isBatting =
      innings?.battingTeamId === team.id

    return (
      <div className="flex items-center justify-between gap-4 py-4">

        <div className="flex items-center gap-3">
          <TeamFlag team={team} />

          <div>
            <h3 className="text-lg font-bold">
              {team.name}
            </h3>

            <p className="text-muted text-xs">
              {isBatting
                ? 'Batting'
                : innings?.innings === 1
                  ? 'Yet to bat'
                  : 'Previous innings'}
            </p>
          </div>
        </div>

        {isBatting && innings ? (
          <div className="text-right">
            <div className="text-3xl font-extrabold tabular-nums sm:text-4xl">
              {innings.totalRuns}/{innings.wickets}
            </div>

            <p className="text-secondary text-sm">
              {innings.overs} / {match.oversPerInnings} overs
            </p>
          </div>
        ) : (
          <span className="text-muted text-sm">
            {innings?.innings === 1 ? '—' : 'See scorecard'}
          </span>
        )}

      </div>
    )
  }

  return (
    <section className="surface-card overflow-hidden">

      <div className="border-b border-[var(--border)] bg-[var(--surface-secondary)] px-5 py-3">

        <div className="flex flex-wrap items-center justify-between gap-2">

          <div className="flex items-center gap-2">

            {!isOnline ? (
  <span className="flex items-center gap-2 text-xs font-bold text-amber-600">
    <span className="h-2 w-2 rounded-full bg-amber-500" />
    OFFLINE
  </span>
) : match.status === 'live' ? (
              <span className="flex items-center gap-2 text-xs font-bold text-red-500">
                <span className="h-2 w-2 animate-pulse rounded-full bg-red-500" />
                LIVE
              </span>
            ) : (
              <span className="text-xs font-bold uppercase">
                {match.status}
              </span>
            )}

            <span className="text-secondary text-xs">
              {match.format} · {match.isDemo ? 'Demo Match' : 'Match'}
            </span>

          </div>

          <span className="flex items-center gap-1 text-xs text-muted">
            <Radio size={14} />
{isOnline ? 'Match Centre' : 'Saved Score'}
          </span>

        </div>
      </div>

      <div className="p-5 sm:p-6">

        <h1 className="text-xl font-bold sm:text-2xl">
          {match.title}
        </h1>

        <div className="text-secondary mt-2 flex items-center gap-2 text-sm">
          <MapPin size={15} />
          {match.venue || 'Venue unavailable'}
        </div>

        <div className="mt-4 divide-y divide-[var(--border)]">
          {renderTeam(match.teamA)}
          {renderTeam(match.teamB)}
        </div>

        {innings && (
          <>
            <div className="mt-3 rounded-md bg-[var(--primary-soft)] px-4 py-3">

              <p className="brand-text text-sm font-semibold">
                {innings.isCompleted
                  ? 'Innings completed'
                  : `${battingTeam.name} batting — Innings ${innings.innings}`}
              </p>

              {innings.target !== null && (
                <p className="brand-text mt-1 text-sm">
                  {Math.max(0, innings.target - innings.totalRuns)}
                  {' runs required from '}
                  {remainingBalls} balls
                </p>
              )}

            </div>

            <div className="mt-5 grid grid-cols-3 divide-x divide-[var(--border)]">

              <div className="text-center">
                <p className="text-muted text-xs">
                  Current Run Rate
                </p>

                <p className="mt-1 text-xl font-bold tabular-nums">
                  {innings.runRate.toFixed(2)}
                </p>
              </div>

              <div className="text-center">
                <p className="text-muted text-xs">
                  Extras
                </p>

                <p className="mt-1 text-xl font-bold">
                  {innings.extras}
                </p>
              </div>

              <div className="text-center">
                <p className="text-muted text-xs">
                  Balls Remaining
                </p>

                <p className="mt-1 text-xl font-bold">
                  {remainingBalls}
                </p>
              </div>

            </div>

            <div className="mt-5">

              <div className="h-1.5 overflow-hidden rounded-full bg-[var(--border)]">
                <div
                  className="h-full rounded-full bg-[var(--primary)] transition-all duration-500"
                  style={{ width: `${progress}%` }}
                />
              </div>

              <div className="text-muted mt-2 flex justify-between text-xs">
                <span className="flex items-center gap-1">
                  <Activity size={13} />
                  Innings progress
                </span>

                <span>
                  {innings.legalBalls}/{totalBalls} balls
                </span>
              </div>

            </div>
          </>
        )}

      </div>

      <div className="text-muted flex items-center justify-between border-t border-[var(--border)] px-5 py-3 text-xs">

        <span className="flex items-center gap-1">
          <Clock3 size={13} />
          Match cycle {match.cycle}
        </span>

        <span>Sequence #{match.lastSeq}</span>

      </div>

    </section>
  )
}