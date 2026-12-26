import { useEffect } from 'react'

import Header from './components/layout/Header'
import MatchCentre from './pages/MatchCentre'
import AuthModal from './components/auth/AuthModal'

import { useThemeStore } from './store/themeStore'
import { useAuthStore } from './store/authStore'
import { getCurrentUser } from './api/auth'
import OfflineBanner from './components/ui/OfflineBanner'

export default function App() {
  const theme = useThemeStore((state) => state.theme)

  const authModalOpen = useAuthStore(
    (state) => state.authModalOpen
  )

  const token = useAuthStore(
    (state) => state.token
  )

  const setUser = useAuthStore(
    (state) => state.setUser
  )

  useEffect(() => {
    document.documentElement.classList.toggle(
      'dark',
      theme === 'dark'
    )
  }, [theme])

  useEffect(() => {
    if (!token) return

    let cancelled = false

    void getCurrentUser()
      .then((user) => {
        if (
          !cancelled &&
          useAuthStore.getState().token === token
        ) {
          setUser(user)
        }
      })
      .catch((error) => {
        console.warn(
          'Session validation failed:',
          error.message
        )
      })

    return () => {
      cancelled = true
    }
  }, [token, setUser])

  return (
    <>
     <Header />
<OfflineBanner />
      <main id="home" className="app-container py-5">
        <MatchCentre />
      </main>

      <footer className="mt-8 border-t border-[var(--border)] bg-[var(--surface)]">

        <div className="app-container text-muted flex flex-wrap justify-between gap-3 py-5 text-xs">

          <span>© 2026 Krikbuzz Live</span>

          <span>AI-powered cricket match centre</span>

          <span>Simulated cricket match</span>

        </div>

      </footer>

      {authModalOpen && <AuthModal />}
    </>
  )
}