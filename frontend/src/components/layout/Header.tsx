
import { useEffect, useRef, useState } from 'react'

import {
  Activity,
  UserCircle,
  ChevronDown,
  LogOut,
  Mail,
  ShieldCheck,
  UserRound,
  Download,
} from 'lucide-react'

import ThemeToggle from '../ui/ThemeToggle'
import { useAuthStore } from '../../store/authStore'

interface InstallPromptEvent extends Event {
  prompt(): Promise<void>

  userChoice: Promise<{
    outcome: 'accepted' | 'dismissed'
    platform: string
  }>
}

export default function Header() {
  const user = useAuthStore((state) => state.user)

  const isAuthenticated = useAuthStore(
    (state) => state.isAuthenticated
  )

  const openAuthModal = useAuthStore(
    (state) => state.openAuthModal
  )

  const logout = useAuthStore(
    (state) => state.logout
  )

  const [menuOpen, setMenuOpen] = useState(false)

  const [installPrompt, setInstallPrompt] =
    useState<InstallPromptEvent | null>(null)

  const [isInstalling, setIsInstalling] =
    useState(false)

  const [isInstalled, setIsInstalled] = useState(
    () =>
      window.matchMedia(
        '(display-mode: standalone)'
      ).matches
  )

  const menuRef = useRef<HTMLDivElement>(null)

  // PWA installation
  useEffect(() => {
    function handleInstallPrompt(event: Event) {
      event.preventDefault()

      setInstallPrompt(
        event as InstallPromptEvent
      )
    }

    function handleInstalled() {
      setIsInstalled(true)
      setInstallPrompt(null)
    }

    window.addEventListener(
      'beforeinstallprompt',
      handleInstallPrompt
    )

    window.addEventListener(
      'appinstalled',
      handleInstalled
    )

    return () => {
      window.removeEventListener(
        'beforeinstallprompt',
        handleInstallPrompt
      )

      window.removeEventListener(
        'appinstalled',
        handleInstalled
      )
    }
  }, [])

  async function handleInstall() {
    if (!installPrompt || isInstalling) return

    setIsInstalling(true)

    try {
      await installPrompt.prompt()

      const choice =
        await installPrompt.userChoice

      if (choice.outcome === 'accepted') {
        setIsInstalled(true)
      }
    } catch (error) {
      console.warn(
        'PWA installation failed:',
        error
      )
    } finally {
      setInstallPrompt(null)
      setIsInstalling(false)
    }
  }

  // Account dropdown
  useEffect(() => {
    function handleOutsideClick(event: MouseEvent) {
      if (
        menuRef.current &&
        !menuRef.current.contains(event.target as Node)
      ) {
        setMenuOpen(false)
      }
    }

    function handleEscape(event: KeyboardEvent) {
      if (event.key === 'Escape') {
        setMenuOpen(false)
      }
    }

    document.addEventListener(
      'mousedown',
      handleOutsideClick
    )

    document.addEventListener(
      'keydown',
      handleEscape
    )

    return () => {
      document.removeEventListener(
        'mousedown',
        handleOutsideClick
      )

      document.removeEventListener(
        'keydown',
        handleEscape
      )
    }
  }, [])

  function handleLogout() {
    logout()
    setMenuOpen(false)
  }

  const initials =
    user?.name
      .trim()
      .split(/\s+/)
      .slice(0, 2)
      .map((word) => word.charAt(0))
      .join('')
      .toUpperCase() || 'U'

  return (
    <header
      className="sticky top-0 z-40 shadow-sm"
      style={{
        background: 'var(--header)',
        color: 'var(--header-text)',
      }}
    >
      <div className="app-container flex h-16 items-center justify-between gap-2">

        {/* Brand */}

        <a
          href="#home"
          className="flex shrink-0 items-center gap-2"
        >
          <Activity size={29} strokeWidth={2.5} />

          <div className="flex items-baseline gap-1">
            <span className="text-xl font-extrabold tracking-tight sm:text-2xl">
              krikbuzz
            </span>

            <span className="text-xs font-bold uppercase tracking-widest text-emerald-200">
              live
            </span>
          </div>
        </a>

        {/* Desktop navigation */}

        <nav className="hidden items-center gap-5 lg:flex">

          <a
            href="#home"
            className="font-semibold hover:text-emerald-200"
          >
            Home
          </a>

          <a
            href="#live"
            className="font-medium hover:text-emerald-200"
          >
            Live Scores
          </a>

          <a
            href="#matches"
            className="font-medium hover:text-emerald-200"
          >
            Matches
          </a>

          <a
            href="#leaderboard"
            className="font-medium hover:text-emerald-200"
          >
            Leaderboard
          </a>

        </nav>

        {/* Installation, theme and authentication */}

        <div className="flex shrink-0 items-center gap-1 sm:gap-3">

          {installPrompt && !isInstalled && (
            <button
              type="button"
              title="Install Krikbuzz Live"
              aria-label="Install Krikbuzz Live"
              disabled={isInstalling}
              onClick={() => void handleInstall()}
              className="flex items-center gap-2 rounded-lg border border-white/25 bg-white/10 p-2 text-sm font-semibold transition hover:bg-white/20 disabled:opacity-50"
            >
              <Download size={18} />

              <span className="hidden xl:inline">
                {isInstalling
                  ? 'Installing...'
                  : 'Install App'}
              </span>
            </button>
          )}

          <ThemeToggle />

          {isAuthenticated && user ? (

            <div
              ref={menuRef}
              className="relative"
            >

              <button
                type="button"
                aria-label="Account menu"
                aria-expanded={menuOpen}
                onClick={() => setMenuOpen(!menuOpen)}
                className="flex items-center gap-2 rounded-lg p-1.5 hover:bg-white/10"
              >

                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-white/20 text-sm font-bold">
                  {initials}
                </div>

                <div className="hidden max-w-28 text-left sm:block">

                  <p className="truncate text-sm font-semibold">
                    {user.name.split(' ')[0]}
                  </p>

                  <p className="text-xs capitalize text-emerald-200">
                    {user.role}
                  </p>

                </div>

                <ChevronDown
                  size={16}
                  className={`transition-transform ${
                    menuOpen ? 'rotate-180' : ''
                  }`}
                />

              </button>

              {menuOpen && (

                <div className="surface-card absolute right-0 top-full mt-3 w-64 overflow-hidden text-[var(--text-primary)] shadow-xl">

                  <div className="border-b border-[var(--border)] p-4">

                    <div className="flex items-center gap-3">

                      <div className="brand-text flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-[var(--primary-soft)] font-bold">
                        {initials}
                      </div>

                      <div className="min-w-0">

                        <p className="truncate font-bold">
                          {user.name}
                        </p>

                        <p className="text-secondary flex items-center gap-1 text-xs">
                          <Mail size={12} />

                          <span className="truncate">
                            {user.email}
                          </span>
                        </p>

                      </div>

                    </div>

                    <div className="brand-text mt-3 inline-flex items-center gap-1.5 rounded-md bg-[var(--primary-soft)] px-2 py-1 text-xs font-semibold">

                      {user.role === 'admin' ? (
                        <ShieldCheck size={13} />
                      ) : (
                        <UserRound size={13} />
                      )}

                      {user.role === 'admin'
                        ? 'Administrator'
                        : 'Cricket Fan'}

                    </div>

                  </div>

                  <div className="p-2">

                    <button
                      type="button"
                      onClick={handleLogout}
                      className="flex w-full items-center gap-3 rounded-md px-3 py-3 text-sm font-semibold text-red-500 hover:bg-red-500/10"
                    >
                      <LogOut size={18} />
                      Sign out
                    </button>

                  </div>

                </div>

              )}

            </div>

          ) : (

            <button
              type="button"
              aria-label="Sign in"
              onClick={openAuthModal}
              className="flex items-center gap-2 rounded-md p-2 hover:bg-white/10"
            >

              <UserCircle size={24} />

              <span className="hidden font-medium sm:inline">
                Sign in
              </span>

            </button>

          )}

        </div>

      </div>

      {/* Mobile navigation */}

      <nav className="app-container flex gap-6 overflow-x-auto pb-3 text-sm lg:hidden">

        <a href="#home" className="shrink-0">
          Home
        </a>

        <a href="#live" className="shrink-0">
          Live Scores
        </a>

        <a href="#matches" className="shrink-0">
          Matches
        </a>

        <a href="#leaderboard" className="shrink-0">
          Leaderboard
        </a>

      </nav>

    </header>
  )
}
