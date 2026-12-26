import {
  Sparkles,
  Database,
  ShieldCheck,
  Zap,
} from 'lucide-react'

import AskTheMatch from './AskTheMatch'
import InningsHighlights from './InningsHighlights'

interface AIInsightsProps {
  matchId: string
}

export default function AIInsights({
  matchId,
}: AIInsightsProps) {
  return (
    <div className="space-y-4">

      {/* AI Introduction */}

      <section className="surface-card p-5">

        <div className="flex items-center gap-3">

          <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[var(--primary-soft)]">

            <Sparkles
              size={26}
              className="brand-text"
            />

          </div>

          <div>

            <h2 className="text-xl font-bold">
              Krikbuzz AI Insights
            </h2>

            <p className="text-secondary mt-1 text-sm">
              Experience cricket with intelligent,
              data-driven match analysis.
            </p>

          </div>

        </div>

        <div className="mt-5 grid grid-cols-1 gap-2 sm:grid-cols-3">

          <div className="flex items-center gap-2 rounded-lg bg-[var(--surface-secondary)] p-3">

            <Database
              size={17}
              className="brand-text shrink-0"
            />

            <span className="text-xs font-semibold">
              Data grounded
            </span>

          </div>

          <div className="flex items-center gap-2 rounded-lg bg-[var(--surface-secondary)] p-3">

            <Zap
              size={17}
              className="brand-text shrink-0"
            />

            <span className="text-xs font-semibold">
              Live insights
            </span>

          </div>

          <div className="flex items-center gap-2 rounded-lg bg-[var(--surface-secondary)] p-3">

            <ShieldCheck
              size={17}
              className="brand-text shrink-0"
            />

            <span className="text-xs font-semibold">
              Match-focused AI
            </span>

          </div>

        </div>

      </section>

      <AskTheMatch matchId={matchId} />

      <InningsHighlights matchId={matchId} />

    </div>
  )
}