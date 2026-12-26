export const matchTabs = [
  'Live',
  'Scorecard',
  'Commentary',
  'Predictions',
  'Leaderboard',
  'Fan Chat',
  'AI Insights',
] as const

export type MatchTab = typeof matchTabs[number]

interface Props {
  activeTab: MatchTab
  onChange: (tab: MatchTab) => void
}

export default function MatchTabs({
  activeTab,
  onChange,
}: Props) {
  return (
    <nav
      aria-label="Match navigation"
      className="surface-card flex overflow-x-auto"
    >
      {matchTabs.map((tab) => (
        <button
          key={tab}
          type="button"
          aria-pressed={activeTab === tab}
          onClick={() => onChange(tab)}
          className={`shrink-0 border-b-2 px-5 py-4 text-sm font-semibold transition-colors ${
            activeTab === tab
              ? 'border-[var(--primary)] text-[var(--primary)]'
              : 'border-transparent text-[var(--text-secondary)] hover:bg-[var(--surface-hover)]'
          }`}
        >
          {tab}
        </button>
      ))}
    </nav>
  )
}