import axios from 'axios'

import { useAuthStore } from '../store/authStore'

export const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_URL ||
    'http://127.0.0.1:8000',

  timeout: 15000,

  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

api.interceptors.response.use(
  (response) => response,

  (error) => {
    const status = error.response?.status
    const url = error.config?.url || ''
    const currentToken = useAuthStore.getState().token

    const requestToken =
      error.config?.headers?.Authorization

    const isAuthRequest =
      url.includes('/api/auth/login') ||
      url.includes('/api/auth/signup')

    if (
      status === 401 &&
      !isAuthRequest &&
      currentToken &&
      requestToken === `Bearer ${currentToken}`
    ) {
      useAuthStore.getState().logout()
    }

    return Promise.reject(error)
  }
)