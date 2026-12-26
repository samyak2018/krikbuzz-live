import {
  Sparkles,
  Target,
  Crosshair,
  Trophy,
  RefreshCw,
  Loader2,
  Clock,
  ChartNoAxesCombined,
} from 'lucide-react'

import { useInningsSummaries } from '../../hooks/useAI'

interface InningsHighlightsProps {
  matchId: string
}

const highlightLabels = [
  'Batting performance',
  'Bowling performance',
  'Innings result',
]

const highlightIcons = [
  Target,
  Crosshair,
  Trophy,
]

export default function InningsHighlights({
  matchId,
}: InningsHighlightsProps) {
  const {
    data: summaries = [],
    isPending,
    isError,
    isFetching,
    refetch,
  } = useInningsSummaries(matchId)

  return (
    <section className="surface-card overflow-hidden">

      {/* Header */}

      <div className="flex items-center justify-between gap-3 border-b border-[var(--border)] p-5">

        <div className="flex items-center gap-3">

          <ChartNoAxesCombined
            size={24}
            className="brand-text"
          />

          <div>

            <h2 className="text-lg font-bold">
              Innings Highlights
            </h2>

            <p className="text-muted text-xs">
              Intelligent summaries of completed innings
            </p>

          </div>

        </div>

        <button
          type="button"
          aria-label="Refresh highlights"
          onClick={() => void refetch()}
          disabled={isFetching}
          className="text-muted rounded-lg p-2 hover:bg-[var(--surface-secondary)]"
        >

          <RefreshCw
            size={18}
            className={
              isFetching ? 'animate-spin' : ''
            }
          />

        </button>

      </div>

      <div className="space-y-4 p-5">

        {/* Loading */}

        {isPending && (

          <div className="flex justify-center py-10">

            <Loader2
              size={25}
              className="brand-text animate-spin"
            />

          </div>

        )}

        {/* Error */}

        {isError && (

          <div className="py-6 text-center">

            <p className="text-sm text-red-500">
              Unable to load innings highlights.
            </p>

            <button
              type="button"
              onClick={() => void refetch()}
              className="brand-text mt-3 text-sm font-semibold"
            >
              Try again
            </button>

          </div>

        )}

        {/* Empty State */}

        {!isPending &&
          !isError &&
          summaries.length === 0 && (

          <div className="py-10 text-center">

            <Clock
              size={38}
              className="text-muted mx-auto mb-3"
            />

            <h3 className="font-bold">
              Waiting for innings highlights
            </h3>

            <p className="text-secondary mt-2 text-sm">
              Highlights will appear automatically
              after an innings is completed and
              processed.
            </p>

          </div>

        )}

        {/* Summary Cards */}

        {summaries.map((summary) => (

          <article
            key={summary.id}
            className="overflow-hidden rounded-xl border border-[var(--border)]"
          >

            <div className="flex items-center justify-between gap-3 bg-[var(--surface-secondary)] p-4">

              <div>

                <h3 className="font-bold">
                  Innings {summary.innings}
                </h3>

                <p className="text-muted mt-1 text-xs">
                  Completed · Demo cycle {summary.cycle}
                </p>

              </div>

              <div className="text-right">

                <p className="text-2xl font-bold">
                  {summary.totalRuns}/{summary.wickets}
                </p>

                <p className="text-muted text-xs">
                  Final score
                </p>

              </div>

            </div>

            <div className="space-y-3 p-4">

              <div className="flex items-center gap-2">

                <Sparkles
                  size={15}
                  className="brand-text"
                />

                <span className="brand-text text-xs font-semibold">

                  {summary.status === 'generated'
                    ? 'AI-generated summary'
                    : 'Statistics-based summary'}

                </span>

              </div>

              {summary.highlights.map(
                (highlight, index) => {

                  const Icon =
                    highlightIcons[index] ?? Sparkles

                  return (

                    <div
                      key={index}
                      className="flex items-start gap-3 rounded-lg bg-[var(--surface-secondary)] p-3"
                    >

                      <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-[var(--primary-soft)]">

                        <Icon
                          size={19}
                          className="brand-text"
                        />

                      </div>

                      <div className="min-w-0">

                        <h4 className="text-sm font-semibold">

                          {highlightLabels[index] ??
                            'Match highlight'}

                        </h4>

                        <p className="text-secondary mt-1 break-words text-sm leading-relaxed">
                          {highlight}
                        </p>

                      </div>

                    </div>

                  )
                }
              )}

              {summary.generatedAt && (

                <p className="text-muted text-xs">

                  Updated:{' '}

                  {new Date(
                    summary.generatedAt
                  ).toLocaleString()}

                </p>

              )}

            </div>

          </article>

        ))}

      </div>

    </section>
  )
}