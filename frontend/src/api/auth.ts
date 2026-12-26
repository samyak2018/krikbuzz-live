import { api } from './client'

import type {
  User,
  AuthResponse,
  LoginRequest,
  SignupRequest,
} from '../types/auth'

export async function login(
  payload: LoginRequest
): Promise<AuthResponse> {
  const response = await api.post<AuthResponse>(
    '/api/auth/login',
    payload
  )

  return response.data
}

export async function signup(
  payload: SignupRequest
): Promise<AuthResponse> {
  const response = await api.post<AuthResponse>(
    '/api/auth/signup',
    payload
  )

  return response.data
}

export async function getCurrentUser(): Promise<User> {
  const response = await api.get<User>(
    '/api/auth/me'
  )

  return response.data
}