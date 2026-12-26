import { useState } from 'react'
import type { FormEvent } from 'react'

import {
  Activity,
  X,
  Mail,
  LockKeyhole,
  UserRound,
  Eye,
  EyeOff,
  LoaderCircle,
  AlertCircle,
} from 'lucide-react'

import axios from 'axios'

import { login, signup } from '../../api/auth'
import { useAuthStore } from '../../store/authStore'

export default function AuthModal() {
  const closeAuthModal = useAuthStore(
    (state) => state.closeAuthModal
  )

  const setSession = useAuthStore(
    (state) => state.setSession
  )

  const [mode, setMode] =
    useState<'login' | 'signup'>('login')

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  const [showPassword, setShowPassword] =
    useState(false)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const isSignup = mode === 'signup'

  const inputClass =
    'w-full rounded-lg border border-[var(--border)] bg-[var(--surface-secondary)] py-3 pl-11 pr-4 text-sm outline-none focus:border-[var(--primary)]'

  async function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault()

    if (loading) return

    setError('')
    setLoading(true)

    try {
      const session = isSignup
        ? await signup({
            name: name.trim(),
            email: email.trim(),
            password,
          })
        : await login({
            email: email.trim(),
            password,
          })

      setSession(session)
    } catch (err) {
      if (axios.isAxiosError(err)) {
        const detail = err.response?.data?.detail

        setError(
          typeof detail === 'string'
            ? detail
            : 'Unable to authenticate. Check your details and try again.'
        )
      } else {
        setError('Something went wrong. Try again.')
      }
    } finally {
      setLoading(false)
    }
  }

  function switchMode() {
    setMode(isSignup ? 'login' : 'signup')
    setError('')
    setPassword('')
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-black/60 p-4 backdrop-blur-sm">

      <section
        role="dialog"
        aria-modal="true"
        aria-labelledby="auth-title"
        className="surface-card relative my-auto w-full max-w-md p-7 shadow-2xl sm:p-9"
      >

        <button
          type="button"
          aria-label="Close authentication"
          disabled={loading}
          onClick={closeAuthModal}
          className="text-muted absolute right-4 top-4 rounded-lg p-2 hover:bg-[var(--surface-secondary)]"
        >
          <X size={20} />
        </button>

        <div className="mb-7 text-center">

          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-[var(--primary-soft)]">

            <Activity
              size={30}
              className="brand-text"
            />

          </div>

          <h2
            id="auth-title"
            className="text-2xl font-extrabold"
          >
            {isSignup
              ? 'Join Krikbuzz Live'
              : 'Welcome back'}
          </h2>

          <p className="text-secondary mt-2 text-sm">
            {isSignup
              ? 'Predict. Compete. Experience cricket.'
              : 'Sign in to your cricket experience.'}
          </p>

        </div>

        <div className="mb-6 grid grid-cols-2 rounded-lg bg-[var(--surface-secondary)] p-1">

          {(['login', 'signup'] as const).map(
            (item) => (
              <button
                key={item}
                type="button"
                disabled={loading}
                onClick={() => {
                  setMode(item)
                  setError('')
                  setPassword('')
                }}
                className={`rounded-md py-2.5 text-sm font-semibold ${
                  mode === item
                    ? 'bg-[var(--surface)] shadow-sm brand-text'
                    : 'text-secondary'
                }`}
              >
                {item === 'login'
                  ? 'Sign in'
                  : 'Create account'}
              </button>
            )
          )}

        </div>

        <form
          onSubmit={handleSubmit}
          className="space-y-4"
        >

          {isSignup && (
            <div>
              <label
                htmlFor="auth-name"
                className="mb-2 block text-sm font-semibold"
              >
                Full name
              </label>

              <div className="relative">
                <UserRound
                  size={18}
                  className="text-muted absolute left-4 top-3.5"
                />

                <input
                  id="auth-name"
                  className={inputClass}
                  placeholder="Your full name"
                  autoComplete="name"
                  value={name}
                  onChange={(e) =>
                    setName(e.target.value)
                  }
                  minLength={2}
                  maxLength={100}
                  required
                />
              </div>
            </div>
          )}

          <div>
            <label
              htmlFor="auth-email"
              className="mb-2 block text-sm font-semibold"
            >
              Email address
            </label>

            <div className="relative">

              <Mail
                size={18}
                className="text-muted absolute left-4 top-3.5"
              />

              <input
                id="auth-email"
                type="email"
                className={inputClass}
                placeholder="you@example.com"
                autoComplete="email"
                value={email}
                onChange={(e) =>
                  setEmail(e.target.value)
                }
                required
              />

            </div>
          </div>

          <div>
            <label
              htmlFor="auth-password"
              className="mb-2 block text-sm font-semibold"
            >
              Password
            </label>

            <div className="relative">

              <LockKeyhole
                size={18}
                className="text-muted absolute left-4 top-3.5"
              />

              <input
                id="auth-password"
                type={showPassword ? 'text' : 'password'}
                className={`${inputClass} pr-12`}
                placeholder="Enter your password"
                autoComplete={
                  isSignup
                    ? 'new-password'
                    : 'current-password'
                }
                value={password}
                onChange={(e) =>
                  setPassword(e.target.value)
                }
                minLength={isSignup ? 8 : undefined}
                maxLength={128}
                required
              />

              <button
                type="button"
                aria-label={
                  showPassword
                    ? 'Hide password'
                    : 'Show password'
                }
                onClick={() =>
                  setShowPassword(!showPassword)
                }
                className="text-muted absolute right-4 top-3.5"
              >
                {showPassword
                  ? <EyeOff size={18} />
                  : <Eye size={18} />}
              </button>

            </div>

            {isSignup && (
              <p className="text-muted mt-2 text-xs">
                Use at least 8 characters.
              </p>
            )}

          </div>

          {error && (
            <div
              role="alert"
              className="flex items-start gap-2 rounded-lg border border-red-500/20 bg-red-500/10 p-3 text-sm text-red-500"
            >
              <AlertCircle
                size={17}
                className="shrink-0"
              />
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="primary-button w-full py-3.5 disabled:opacity-60"
          >
            {loading && (
              <LoaderCircle
                size={18}
                className="animate-spin"
              />
            )}

            {loading
              ? 'Please wait...'
              : isSignup
                ? 'Create account'
                : 'Sign in'}
          </button>

        </form>

        <p className="text-secondary mt-6 text-center text-sm">
          {isSignup
            ? 'Already have an account?'
            : 'New to Krikbuzz?'}

          {' '}

          <button
            type="button"
            disabled={loading}
            onClick={switchMode}
            className="brand-text font-bold"
          >
            {isSignup ? 'Sign in' : 'Join now'}
          </button>
        </p>

      </section>

    </div>
  )
}