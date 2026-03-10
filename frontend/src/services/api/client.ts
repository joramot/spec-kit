import axios, { type AxiosInstance } from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL ?? '/api/v1'

export const apiClient: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 30_000,
})

// Attach JWT token from localStorage (Zustand persist key)
apiClient.interceptors.request.use(config => {
  try {
    const stored = localStorage.getItem('eam-auth')
    if (stored) {
      const { state } = JSON.parse(stored) as { state: { token: string | null } }
      if (state.token) {
        config.headers.Authorization = `Bearer ${state.token}`
      }
    }
  } catch {
    // ignore parse errors
  }
  return config
})

// Redirect to login on 401
apiClient.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('eam-auth')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  },
)
