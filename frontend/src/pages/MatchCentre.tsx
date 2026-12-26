
import { useState } from 'react'

import {
  RefreshCw,
  AlertCircle,
  Trophy,
  Sparkles,
  MessageCircle,
} from 'lucide-react'

import { useMatch } from '../hooks/useMatches'
import { useLiveMatch } from '../hooks/useLiveMatch'
import { useScorecard } from '../hooks/useScorecard'
import { useOnlineStatus } from '../hooks/useOnlineStatus'

import Scoreboard from '../components/cricket/Scoreboard'
import MatchTabs from '../components/cricket/MatchTabs'
import CommentaryFeed from '../components/cricket/CommentaryFeed'
import ConnectionIndicator from '../components/ui/ConnectionIndicator'
import Scorecard from '../components/cricket/Scorecard'
import PredictionPanel from '../components/cricket/PredictionPanel'
import Leaderboard from '../components/cricket/Leaderboard'
import FanChat from '../components/cricket/FanChat'
import AIInsights from '../components/cricket/AIInsights'
import WicketNotifications from '../components/cricket/WicketNotifications'

import type { MatchTab } from '../components/cricket/MatchTabs'
import type { Match } from '../types/cricket'


interface LiveMatchProps {
  match: Match
  isFetching: boolean
  onRefresh: () => void
}


// =====================================================
// LIVE MATCH
// =====================================================

function LiveMatch({
  match,
  isFetching,
  onRefresh,
}: LiveMatchProps) {

  const [activeTab, setActiveTab] =
    useState<MatchTab>('Live')

  // Keep the initial WebSocket sequence stable.
  const [initialSeq] = useState(match.lastSeq)

  const { balls, status } = useLiveMatch(
    match.id,
    initialSeq
  )

  // =====================================================
  // ONLINE STATUS AND SCORECARD PREFETCHING
  // =====================================================

  const isOnline = useOnlineStatus()

  useScorecard(match.id)

  // =====================================================
  // OFFLINE MODE
  // =====================================================

  if (!isOnline) {
    return (
      <div className="space-y-4">

        <div className="flex items-center justify-between">

          <h2 className="text-lg font-bold">
            Saved Cricket Scores
          </h2>

          <span className="rounded-full bg-amber-500/10 px-3 py-1 text-xs font-semibold text-amber-600">
            Offline
          </span>

        </div>

        <Scoreboard match={match} />

        <Scorecard matchId={match.id} />

      </div>
    )
  }

  // =====================================================
  // ONLINE LIVE MATCH
  // =====================================================

  return (
    <div id="live" className="space-y-4">

      {/* Live Match Header */}

      <div className="flex flex-wrap items-center justify-between gap-3">

        <h2 className="text-lg font-bold">
          Live Cricket Scores
        </h2>

        <div className="flex items-center gap-5">

          <ConnectionIndicator status={status} />

          <button
            type="button"
            onClick={onRefresh}
            disabled={isFetching}
            className="text-secondary flex items-center gap-2 text-sm"
          >
            <RefreshCw
              size={15}
              className={
                isFetching ? 'animate-spin' : ''
              }
            />

            Refresh
          </button>

        </div>

      </div>

      {/* Live Scoreboard */}

      <Scoreboard match={match} />

      {/* Match Navigation */}

      <MatchTabs
        activeTab={activeTab}
        onChange={setActiveTab}
      />

      {/* Main Content */}

      <div className="grid items-start gap-4 lg:grid-cols-[minmax(0,1fr)_340px]">

        <div className="min-w-0">

          {/* Live and Commentary */}

          {activeTab === 'Live' ||
          activeTab === 'Commentary' ? (

            <CommentaryFeed balls={balls} />

          ) : activeTab === 'Scorecard' ? (

            <Scorecard matchId={match.id} />

          ) : activeTab === 'Predictions' ? (

            <PredictionPanel matchId={match.id} />

          ) : activeTab === 'Leaderboard' ? (

            <Leaderboard matchId={match.id} />

          ) : activeTab === 'Fan Chat' ? (

            <FanChat matchId={match.id} />

          ) : activeTab === 'AI Insights' ? (

            <AIInsights matchId={match.id} />

          ) : (

            <section className="surface-card min-h-64 p-5">

              <h2 className="text-lg font-bold">
                {activeTab}
              </h2>

              <p className="text-muted mt-5 border-t border-[var(--border)] pt-5">
                {activeTab} integration is in progress.
              </p>

            </section>

          )}

        </div>

        {/* Right Sidebar */}

        <aside className="space-y-4">
          <WicketNotifications matchId={match.id} />

          {/* Predictions */}

          <section className="surface-card p-5">

            <div className="flex items-center gap-2">

              <Trophy
                size={20}
                className="text-amber-500"
              />

              <h3 className="font-bold">
                Predict the Over
              </h3>

            </div>

            <p className="text-secondary mt-2 text-sm">
              How many runs will be scored in the next over?
            </p>

            <div className="mt-4 grid grid-cols-3 gap-2">

              {['0-5', '6-10', '11+'].map((bucket) => (

                <button
                  key={bucket}
                  type="button"
                  onClick={() =>
                    setActiveTab('Predictions')
                  }
                  className="rounded-md border border-[var(--border)] bg-[var(--surface-secondary)] py-3 font-bold transition hover:border-[var(--primary)]"
                >
                  {bucket}
                </button>

              ))}

            </div>

            <p className="text-muted mt-3 text-xs">
              Exact: +10 points | Adjacent: +3 points
            </p>

            <button
              type="button"
              onClick={() =>
                setActiveTab('Leaderboard')
              }
              className="brand-text mt-4 w-full border-t border-[var(--border)] pt-3 text-sm font-semibold"
            >
              View Leaderboard
            </button>

          </section>

          {/* AI Assistant */}

          <section className="surface-card p-5">

            <div className="flex items-center gap-2">

              <Sparkles
                size={20}
                className="brand-text"
              />

              <h3 className="font-bold">
                Ask the Match
              </h3>

            </div>

            <p className="text-secondary my-3 text-sm">
              Get AI-powered answers based on recorded
              match statistics.
            </p>

            <button
              type="button"
              onClick={() =>
                setActiveTab('AI Insights')
              }
              className="primary-button w-full"
            >
              <Sparkles size={16} />

              Explore AI Insights
            </button>

          </section>

          {/* Fan Chat */}

          <section className="surface-card p-5">

            <div className="flex items-center gap-2">

              <MessageCircle
                size={20}
                className="brand-text"
              />

              <h3 className="font-bold">
                Fan Discussion
              </h3>

            </div>

            <p className="text-secondary my-3 text-sm">
              Join the live conversation with cricket fans
              in our AI-moderated community.
            </p>

            <button
              type="button"
              onClick={() =>
                setActiveTab('Fan Chat')
              }
              className="primary-button w-full"
            >
              <MessageCircle size={16} />

              Open Fan Chat
            </button>

            <p className="text-muted mt-3 text-center text-xs">
              Real-time messaging | AI moderation
            </p>

          </section>

        </aside>

      </div>

    </div>
  )
}


// =====================================================
// MATCH CENTRE PAGE
// =====================================================

export default function MatchCentre() {

  const {
    data: match,
    isPending,
    isError,
    isFetching,
    refetch,
  } = useMatch('demo')

  // =====================================================
  // LOADING STATE
  // =====================================================

  if (isPending) {
    return (
      <div className="surface-card animate-pulse space-y-5 p-6">

        <div className="h-5 w-40 rounded bg-[var(--border)]" />

        <div className="h-10 w-64 max-w-full rounded bg-[var(--border)]" />

        <div className="h-20 rounded bg-[var(--border)]" />

        <div className="h-20 rounded bg-[var(--border)]" />

      </div>
    )
  }

  // =====================================================
  // ERROR STATE
  // =====================================================

  if (!match) {
    return (
      <div className="surface-card p-8 text-center">

        <AlertCircle
          size={36}
          className="mx-auto mb-4 text-red-500"
        />

        <h2 className="text-lg font-bold">
          Unable to load match
        </h2>

        <p className="text-secondary my-3">
          {isError
            ? 'Check your backend connection.'
            : 'Match data unavailable.'}
        </p>

        <button
          type="button"
          className="primary-button"
          onClick={() => void refetch()}
        >
          <RefreshCw size={16} />

          Retry
        </button>

      </div>
    )
  }

  // =====================================================
  // MATCH CENTRE
  // =====================================================

  return (
    <LiveMatch
      key={match.id}
      match={match}
      isFetching={isFetching}
      onRefresh={() => void refetch()}
    />
  )
}

