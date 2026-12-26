import {
  Radio,
  Sparkles,
  Zap,
  Loader2,
  ShieldCheck,
} from 'lucide-react'

import type { Ball } from '../../types/cricket'

import BallIndicator from './BallIndicator'


// =====================================================
// COMMENTARY STATUS INDICATOR
// =====================================================

function CommentaryStatusIndicator({
  ball,
}: {
  ball: Ball
}) {
  switch (ball.commentaryStatus) {

    case 'generated':
      return (
        <span className="mt-2 inline-flex items-center gap-1 text-xs font-medium text-emerald-600 dark:text-emerald-400">
          <Sparkles size={12} />
          AI Enhanced
        </span>
      )

    case 'pending':
      return (
        <span className="mt-2 inline-flex items-center gap-1 text-xs font-medium text-amber-600 dark:text-amber-400">
          <Loader2
            size={12}
            className="animate-spin"
          />
          AI Enhancing
        </span>
      )

    case 'failed':
      return (
        <span className="text-muted mt-2 inline-flex items-center gap-1 text-xs">
          <ShieldCheck size={12} />
          Factual Commentary
        </span>
      )

    case 'fallback':
    default:
      return (
        <span className="mt-2 inline-flex items-center gap-1 text-xs font-medium text-blue-600 dark:text-blue-400">
          <Zap size={12} />
          Instant Commentary
        </span>
      )
  }
}


// =====================================================
// COMMENTARY FEED
// =====================================================

export default function CommentaryFeed({
  balls,
}: {
  balls: Ball[]
}) {
  const latest = balls.at(-1)

  const currentBalls = balls.filter(
    (ball) =>
      ball.cycle === latest?.cycle &&
      ball.innings === latest?.innings
  )

  const recent = currentBalls.slice(-12)

  const feed = [...currentBalls]
    .reverse()
    .slice(0, 50)


  function describe(ball: Ball) {
    if (ball.isWicket) return 'Wicket!'
    if (ball.extraType === 'wide') return 'Wide delivery'
    if (ball.extraType === 'no_ball') return 'No-ball'
    if (ball.runsBatter === 6) return 'SIX!'
    if (ball.runsBatter === 4) return 'FOUR!'
    if (ball.runs === 0) return 'Dot ball'

    return `${ball.runs} run${ball.runs === 1 ? '' : 's'}`
  }


  return (
    <section className="surface-card overflow-hidden">

      {/* Header */}

      <div className="border-b border-[var(--border)] p-5">

        <div className="flex items-center gap-2">
          <Radio size={19} className="brand-text" />

          <h2 className="text-lg font-bold">
            Ball-by-ball Commentary
          </h2>
        </div>

        <p className="text-muted mt-2 text-xs">
          Instant match updates with AI enhancement
          for key moments.
        </p>

        <p className="text-muted mt-4 text-xs font-semibold">
          RECENT DELIVERIES
        </p>

        <div className="mt-3 flex flex-wrap gap-2">
          {recent.map((ball) => (
            <BallIndicator
              key={ball.seq}
              ball={ball}
            />
          ))}
        </div>

      </div>


      {/* Empty state */}

      {feed.length === 0 && (
        <p className="text-muted p-6">
          Waiting for deliveries...
        </p>
      )}


      {/* Commentary timeline */}

      <div className="max-h-[650px] overflow-y-auto">

        {feed.map((ball) => (
          <article
            key={ball.seq}
            className="flex gap-4 border-b border-[var(--border)] p-5 last:border-0"
          >

            {/* Delivery indicator */}

            <div className="flex w-12 shrink-0 flex-col items-center gap-2">

              <span className="text-secondary text-xs font-bold">
                {ball.overs}
              </span>

              <BallIndicator ball={ball} />

            </div>


            {/* Commentary content */}

            <div className="min-w-0 flex-1">

              <div className="flex flex-wrap items-center justify-between gap-2">

                <h3 className="font-bold">
                  {describe(ball)}
                </h3>

                <span className="text-secondary text-xs tabular-nums">
                  {ball.totalRuns}/{ball.wickets}
                </span>

              </div>

              <p className="text-secondary mt-2 text-sm leading-relaxed">

                {ball.commentary ||
                  `${describe(ball)}. Score ${ball.totalRuns}/${ball.wickets} after ${ball.overs} overs.`}

              </p>

              <CommentaryStatusIndicator ball={ball} />

            </div>

          </article>
        ))}

      </div>

    </section>
  )
}