import { useState } from 'react'
import axios from 'axios'

import {
  Trophy,
  Lock,
  CheckCircle2,
  Clock,
  Target,
  Loader2,
} from 'lucide-react'

import { useAuthStore } from '../../store/authStore'

import {
  usePredictionAvailability,
  useMyPredictions,
  useSubmitPrediction,
} from '../../hooks/usePredictions'

import type {
  PredictionBucket,
} from '../../types/prediction'

const buckets: PredictionBucket[] = [
  '0-5',
  '6-10',
  '11+',
]

export default function PredictionPanel({
  matchId,
}: {
  matchId: string
}) {
  const user = useAuthStore((state) => state.user)
  const token = useAuthStore((state) => state.token)

  const openAuthModal = useAuthStore(
    (state) => state.openAuthModal
  )

  const [selected, setSelected] =
    useState<PredictionBucket | null>(null)

  const [feedback, setFeedback] = useState('')
  const [failed, setFailed] = useState(false)

  const availability = usePredictionAvailability(matchId)
  const history = useMyPredictions(matchId)
  const mutation = useSubmitPrediction(matchId)

  const current = availability.data
  const predictions = history.data ?? []

  const existing = predictions.find(
    (prediction) =>
      prediction.cycle === current?.cycle &&
      prediction.innings === current?.innings &&
      prediction.over === current?.over
  )

  const totalPoints = predictions.reduce(
    (total, prediction) =>
      total + (prediction.points ?? 0),
    0
  )

  const exactPredictions = predictions.filter(
    (prediction) => prediction.points === 10
  ).length

  const disabled =
    !current?.isOpen ||
    Boolean(existing) ||
    mutation.isPending ||
    user?.role === 'admin'

  async function handleSubmit() {
    if (!user || !token) {
      openAuthModal()
      return
    }

    if (
      disabled ||
      !selected ||
      !current?.innings ||
      !current.over
    ) {
      return
    }

    setFeedback('')
    setFailed(false)

    try {
      const result = await mutation.mutateAsync({
        innings: current.innings,
        over: current.over,
        bucket: selected,
      })

      setFeedback(
        `Prediction submitted for over ${result.over}.`
      )

      setSelected(null)
    } catch (error) {
      setFailed(true)

      const detail = axios.isAxiosError(error)
        ? error.response?.data?.detail
        : null

      setFeedback(
        typeof detail === 'string'
          ? detail
          : 'Unable to submit prediction. Please try again.'
      )
    }
  }

  return (
    <div className="space-y-4">

      <section className="surface-card p-5">

        <div className="flex items-center gap-3">

          <div className="rounded-xl bg-amber-500/10 p-3">
            <Trophy
              size={26}
              className="text-amber-500"
            />
          </div>

          <div>
            <h2 className="text-xl font-extrabold">
              Predict & Win
            </h2>

            <p className="text-muted text-sm">
              Predict the over and earn points.
            </p>
          </div>

        </div>

        <div className="my-5 border-t border-[var(--border)]" />

        {availability.isPending ? (

          <p className="text-muted flex items-center gap-2 text-sm">
            <Loader2 size={16} className="animate-spin" />
            Checking prediction availability...
          </p>

        ) : availability.isError ? (

          <p className="text-sm text-red-500">
            Unable to load prediction availability.
          </p>

        ) : current?.isOpen ? (

          <div className="flex flex-wrap items-center justify-between gap-3">

            <div>
              <p className="text-muted text-xs">
                Upcoming over
              </p>

              <p className="mt-1 text-lg font-bold">
                Innings {current.innings} - Over {current.over}
              </p>
            </div>

            <span className="rounded-full bg-emerald-500/10 px-3 py-1 text-xs font-bold text-emerald-600">
              {existing ? 'Submitted' : 'Open'}
            </span>

          </div>

        ) : (

          <p className="text-muted flex items-center gap-2 text-sm">
            <Lock size={16} />
            No upcoming over available.
          </p>

        )}

        <h3 className="mt-5 font-semibold">
          How many runs will be scored?
        </h3>

        <div className="mt-4 grid grid-cols-3 gap-3">

          {buckets.map((bucket) => {
            const active =
              existing?.bucket === bucket ||
              selected === bucket

            return (
              <button
                key={bucket}
                type="button"
                disabled={disabled}
                onClick={() => {
                  setSelected(bucket)
                  setFeedback('')
                }}
                className={`rounded-xl border p-4 text-center transition disabled:cursor-not-allowed ${
                  active
                    ? 'border-[var(--primary)] bg-[var(--primary-soft)]'
                    : 'border-[var(--border)] bg-[var(--surface-secondary)] hover:border-[var(--primary)]'
                }`}
              >
                <p className="text-xl font-extrabold">
                  {bucket}
                </p>

                <p className="text-muted mt-1 text-xs">
                  Runs
                </p>

                {active && (
                  <CheckCircle2
                    size={17}
                    className="brand-text mx-auto mt-2"
                  />
                )}
              </button>
            )
          })}

        </div>

        <button
          type="button"
          onClick={() => void handleSubmit()}
          disabled={
            disabled ||
            (Boolean(user && token) && !selected)
          }
          className="primary-button mt-4 w-full disabled:opacity-50"
        >
          {mutation.isPending ? (
            <Loader2 size={17} className="animate-spin" />
          ) : existing ? (
            <CheckCircle2 size={17} />
          ) : (
            <Target size={17} />
          )}

          {mutation.isPending
            ? 'Submitting...'
            : existing
              ? 'Prediction Submitted'
              : user?.role === 'admin'
                ? 'Fans Only'
                : !user || !token
                  ? 'Sign in to Predict'
                  : 'Submit Prediction'}
        </button>

        {feedback && (
          <p
            role="status"
            className={`mt-3 rounded-lg p-3 text-sm ${
              failed
                ? 'bg-red-500/10 text-red-500'
                : 'bg-emerald-500/10 text-emerald-600'
            }`}
          >
            {feedback}
          </p>
        )}

        <div className="mt-5 grid grid-cols-3 gap-2 border-t border-[var(--border)] pt-5">

          {[
            ['Exact', '+10'],
            ['Adjacent', '+3'],
            ['Incorrect', '0'],
          ].map(([label, points]) => (
            <div key={label} className="text-center">
              <p className="brand-text text-xl font-extrabold">
                {points}
              </p>

              <p className="text-muted text-xs">
                {label}
              </p>
            </div>
          ))}

        </div>

        <p className="text-muted mt-5 flex items-center gap-2 text-xs">
          <Lock size={13} />
          Predictions lock at the first delivery.
        </p>

      </section>

      {/* Personal prediction statistics */}

      {user && token && (

        <section className="surface-card overflow-hidden">

          <div className="p-5">

            <h3 className="text-lg font-bold">
              My Predictions
            </h3>

            <div className="mt-4 grid grid-cols-3 gap-3">

              {[
                ['Recent Points', totalPoints],
                ['Predictions', predictions.length],
                ['Exact', exactPredictions],
              ].map(([label, value]) => (
                <div
                  key={label}
                  className="rounded-lg bg-[var(--surface-secondary)] p-3 text-center"
                >
                  <p className="brand-text text-2xl font-extrabold">
                    {value}
                  </p>

                  <p className="text-muted mt-1 text-xs">
                    {label}
                  </p>
                </div>
              ))}

            </div>

          </div>

          {history.isPending ? (

            <p className="text-muted p-5 text-center text-sm">
              Loading predictions...
            </p>

          ) : history.isError ? (

            <p className="p-5 text-center text-sm text-red-500">
              Unable to load prediction history.
            </p>

          ) : predictions.length === 0 ? (

            <div className="border-t border-[var(--border)] p-8 text-center">

              <Target
                size={30}
                className="text-muted mx-auto mb-3"
              />

              <p className="text-secondary text-sm">
                Your predictions will appear here.
              </p>

            </div>

          ) : (

            <div className="overflow-x-auto">

              <table className="w-full min-w-[480px] text-sm">

                <thead className="text-secondary bg-[var(--surface-secondary)]">
                  <tr>
                    {[
                      'Over',
                      'Prediction',
                      'Actual',
                      'Status',
                      'Points',
                    ].map((heading) => (
                      <th
                        key={heading}
                        className="px-3 py-3 text-left"
                      >
                        {heading}
                      </th>
                    ))}
                  </tr>
                </thead>

                <tbody>

                  {predictions.map((prediction) => (

                    <tr
                      key={prediction.id}
                      className="border-t border-[var(--border)]"
                    >
                      <td className="px-3 py-4">

                        <p className="font-bold">
                          Over {prediction.over}
                        </p>

                        <p className="text-muted text-xs">
                          C{prediction.cycle} / I{prediction.innings}
                        </p>

                      </td>

                      <td className="px-3 py-4 font-semibold">
                        {prediction.bucket}
                      </td>

                      <td className="px-3 py-4">
                        {prediction.actualBucket ?? '-'}
                      </td>

                      <td className="px-3 py-4">

                        {prediction.status === 'pending' ? (

                          <span className="flex items-center gap-1 text-amber-500">
                            <Clock size={13} />
                            Pending
                          </span>

                        ) : prediction.status === 'cancelled' ? (

                          <span className="text-muted">
                            Cancelled
                          </span>

                        ) : (

                          <span className="text-emerald-600">
                            Scored
                          </span>

                        )}

                      </td>

                      <td className="brand-text px-3 py-4 font-bold">
                        {prediction.points === null
                          ? '-'
                          : `+${prediction.points}`}
                      </td>

                    </tr>

                  ))}

                </tbody>

              </table>

            </div>

          )}

          <p className="text-muted p-4 text-xs">
            Showing up to 100 recent predictions.
          </p>

        </section>

      )}

    </div>
  )
}