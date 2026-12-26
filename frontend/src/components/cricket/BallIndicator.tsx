import type { Ball } from '../../types/cricket'

export default function BallIndicator({
  ball,
}: {
  ball: Ball
}) {
  let label = String(ball.runs)

  let color =
    'bg-[var(--surface-secondary)] text-[var(--text-primary)]'

  if (ball.isWicket) {
    label = 'W'
    color = 'bg-red-600 text-white'
  } else if (ball.extraType === 'wide') {
    label = 'WD'
    color = 'bg-amber-500 text-white'
  } else if (ball.extraType === 'no_ball') {
    label = 'NB'
    color = 'bg-amber-500 text-white'
  } else if (ball.runsBatter === 6) {
    color = 'bg-purple-600 text-white'
  } else if (ball.runsBatter === 4) {
    color = 'bg-emerald-600 text-white'
  }

  return (
    <span
      title={`${ball.overs} overs · ${ball.runs} runs`}
      className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-xs font-bold ${color}`}
    >
      {label}
    </span>
  )
}