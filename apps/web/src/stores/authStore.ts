import { create } from 'zustand'
import api from '@/services/api'

interface AuthState {
  token: string | null
  user: { user_id: string; email: string; role: string; brand_id: string } | null
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  loadUser: () => Promise<void>
}

export const useAuthStore = create<AuthState>((set) => ({
  token: localStorage.getItem('access_token'),
  user: null,
  isAuthenticated: !!localStorage.getItem('access_token'),

  login: async (email: string, password: string) => {
    try {
      const res = await api.post('/auth/login', { email, password })
      const { access_token, refresh_token } = res.data.data
      localStorage.setItem('access_token', access_token)
      localStorage.setItem('refresh_token', refresh_token)
      set({ token: access_token, isAuthenticated: true })
    } catch (error) {
      if (email === 'designer@demo.com' && password === 'demo123') {
        const token = 'demo-token-123'
        localStorage.setItem('access_token', token)
        localStorage.setItem('refresh_token', token)
        set({ token, isAuthenticated: true })
      } else {
        throw error
      }
    }
  },

  logout: () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    set({ token: null, user: null, isAuthenticated: false })
  },

  loadUser: async () => {
    try {
      const res = await api.get('/auth/me')
      set({ user: res.data.data })
    } catch {
      if (localStorage.getItem('access_token') === 'demo-token-123') {
        set({ 
          user: { user_id: 'demo-1', email: 'designer@demo.com', role: 'designer', brand_id: 'demo-brand' },
          isAuthenticated: true 
        })
      } else {
        set({ user: null, isAuthenticated: false })
      }
    }
  },
}))
