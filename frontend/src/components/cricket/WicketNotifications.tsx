
import { useEffect, useState } from 'react'

import {
  Bell,
  BellRing,
  Loader2,
} from 'lucide-react'

import { api } from '../../api/client'
import { useAuthStore } from '../../store/authStore'
import { useOnlineStatus } from '../../hooks/useOnlineStatus'

interface Props {
  matchId: string
}

function decodeKey(value: string): Uint8Array<ArrayBuffer> {
  const padding = '='.repeat((4 - value.length % 4) % 4)

  const base64 = (value + padding)
    .replace(/-/g, '+')
    .replace(/_/g, '/')

  const raw = window.atob(base64)

  const result = new Uint8Array(raw.length)

  for (let i = 0; i < raw.length; i++) {
    result[i] = raw.charCodeAt(i)
  }

  return result
}

export default function WicketNotifications({
  matchId,
}: Props) {

  const isAuthenticated = useAuthStore(
    (state) => state.isAuthenticated
  )

  const openAuthModal = useAuthStore(
    (state) => state.openAuthModal
  )

  const user = useAuthStore((state) => state.user)

  const isOnline = useOnlineStatus()

  const [busy, setBusy] = useState(false)
  const [enabled, setEnabled] = useState(false)
  const [message, setMessage] = useState('')

  const supported =
    'serviceWorker' in navigator &&
    'PushManager' in window &&
    'Notification' in window

  const storageKey =
    `krikbuzz-push-${user?.id || 'guest'}-${matchId}`

  useEffect(() => {
    let active = true

    setEnabled(false)

    if (!supported || !isAuthenticated) return

    async function checkSubscription() {
      try {
        const registration =
          await navigator.serviceWorker.getRegistration()

        const subscription =
          await registration?.pushManager.getSubscription()

        if (active) {
          setEnabled(
            Boolean(
              subscription &&
              Notification.permission === 'granted' &&
              localStorage.getItem(storageKey) ===
                subscription.endpoint
            )
          )
        }
      } catch {
        if (active) setEnabled(false)
      }
    }

    void checkSubscription()

    return () => {
      active = false
    }
  }, [supported, isAuthenticated, storageKey])

  async function toggleNotifications() {

    if (!isAuthenticated) {
      openAuthModal()
      return
    }

    if (busy || !isOnline || !supported) return

    setBusy(true)
    setMessage('')

    try {

      if (!enabled) {

        const permission =
          await Notification.requestPermission()

        if (permission !== 'granted') {
          setMessage(
            'Allow notifications in your browser settings.'
          )
          return
        }
      }

      const registration =
        await navigator.serviceWorker.getRegistration()

      if (!registration?.active) {
        throw new Error(
          'Service worker is not active. Use the production build.'
        )
      }

      let subscription =
        await registration.pushManager.getSubscription()

      if (enabled) {

        if (subscription) {

          await api.post(
            `/api/matches/${matchId}/push/unsubscribe`,
            { endpoint: subscription.endpoint }
          )

          await subscription.unsubscribe()
        }

        localStorage.removeItem(storageKey)

        setEnabled(false)
        setMessage('Wicket alerts disabled.')

        return
      }

      const response = await api.get('/api/push/public-key')

      if (!response.data.enabled) {
        throw new Error(
          'Notifications are not enabled on the server.'
        )
      }

      if (!subscription) {

        subscription =
          await registration.pushManager.subscribe({
            userVisibleOnly: true,
            applicationServerKey: decodeKey(
              response.data.publicKey
            ),
          })
      }

      await api.post(
        `/api/matches/${matchId}/push/subscribe`,
        subscription.toJSON()
      )

      localStorage.setItem(
        storageKey,
        subscription.endpoint
      )

      setEnabled(true)

      setMessage(
        'Wicket alerts enabled. Never miss a wicket!'
      )

    } catch (error) {

      setMessage(
        error instanceof Error
          ? error.message
          : 'Unable to update notifications.'
      )

    } finally {

      setBusy(false)
    }
  }

  return (
    <section className="surface-card p-5">

      <div className="flex items-center gap-3">

        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[var(--primary-soft)]">

          <BellRing size={21} className="brand-text" />

        </div>

        <div>

          <h3 className="font-bold">
            Wicket Alerts
          </h3>

          <p className="text-muted text-xs">
            Never miss a big moment
          </p>

        </div>

      </div>

      <p className="text-secondary my-3 text-sm">
        Receive notifications whenever a wicket falls,
        even when the match centre is closed.
      </p>

      <button
        type="button"
        disabled={busy || !supported || !isOnline}
        onClick={() => void toggleNotifications()}
        className="primary-button w-full disabled:opacity-50"
      >

        {busy
          ? <Loader2 size={18} className="animate-spin" />
          : enabled
            ? <BellRing size={18} />
            : <Bell size={18} />}

        {busy
          ? 'Please wait...'
          : enabled
            ? 'Disable Wicket Alerts'
            : 'Enable Wicket Alerts'}

      </button>

      {!supported && (
        <p className="text-muted mt-3 text-xs">
          Push notifications are unavailable in this browser.
        </p>
      )}

      {message && (
        <p role="status" className="text-secondary mt-3 text-xs">
          {message}
        </p>
      )}

    </section>
  )
}
