import { create } from 'zustand'
import { persist } from 'zustand/middleware'

import type { User, AuthResponse } from '../types/auth'

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  authModalOpen: boolean

  setSession: (session: AuthResponse) => void
  setUser: (user: User) => void
  logout: () => void
  openAuthModal: () => void
  closeAuthModal: () => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      authModalOpen: false,

      setSession: (session) =>
        set({
          user: session.user,
          token: session.token,
          isAuthenticated: true,
          authModalOpen: false,
        }),

      setUser: (user) => set({ user }),

      logout: () =>
        set({
          user: null,
          token: null,
          isAuthenticated: false,
          authModalOpen: false,
        }),

      openAuthModal: () =>
        set({ authModalOpen: true }),

      closeAuthModal: () =>
        set({ authModalOpen: false }),
    }),
    {
      name: 'krikbuzz-auth',

      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)