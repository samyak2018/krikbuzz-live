export interface User {
  id: string
  name: string
  email: string
  role: 'fan' | 'admin'
}

export interface LoginRequest {
  email: string
  password: string
}

export interface SignupRequest {
  name: string
  email: string
  password: string
}

export interface AuthResponse {
  token: string
  user: User
}