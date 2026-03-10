import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { apiClient } from '../services/api/client'
import { useAuthStore } from '../store/authStore'

export function LoginPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const login = useAuthStore(s => s.login)
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)
    setLoading(true)
    try {
      // fastapi-users expects form data for login
      const params = new URLSearchParams()
      params.append('username', email)
      params.append('password', password)
      const { data: tokenData } = await apiClient.post('/auth/login', params, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      })
      // Fetch user profile
      const { data: userData } = await apiClient.get('/auth/me', {
        headers: { Authorization: `Bearer ${tokenData.access_token}` },
      })
      login(tokenData.access_token, userData)
      navigate('/dashboard')
    } catch {
      setError('Credenciales incorrectas. Verifica tu email y contraseña.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div
      style={{
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        height: '100vh',
        background: '#f1f5f9',
      }}
    >
      <form
        onSubmit={handleSubmit}
        style={{
          background: 'white',
          padding: 40,
          borderRadius: 8,
          boxShadow: '0 2px 12px rgba(0,0,0,0.1)',
          width: 360,
        }}
      >
        <h1 style={{ marginTop: 0, marginBottom: 24, fontSize: 22 }}>EAM — Iniciar sesión</h1>
        {error && (
          <div
            style={{
              background: '#fef2f2',
              color: '#b91c1c',
              padding: '10px 14px',
              borderRadius: 4,
              marginBottom: 16,
              fontSize: 14,
            }}
          >
            {error}
          </div>
        )}
        <label style={{ display: 'block', marginBottom: 4, fontSize: 14 }}>Email</label>
        <input
          type="email"
          value={email}
          onChange={e => setEmail(e.target.value)}
          required
          style={{ width: '100%', padding: '8px 10px', marginBottom: 16, borderRadius: 4, border: '1px solid #cbd5e1', boxSizing: 'border-box' }}
        />
        <label style={{ display: 'block', marginBottom: 4, fontSize: 14 }}>Contraseña</label>
        <input
          type="password"
          value={password}
          onChange={e => setPassword(e.target.value)}
          required
          style={{ width: '100%', padding: '8px 10px', marginBottom: 24, borderRadius: 4, border: '1px solid #cbd5e1', boxSizing: 'border-box' }}
        />
        <button
          type="submit"
          disabled={loading}
          style={{
            width: '100%',
            padding: '10px',
            background: loading ? '#93c5fd' : '#2563eb',
            color: 'white',
            border: 'none',
            borderRadius: 4,
            cursor: loading ? 'not-allowed' : 'pointer',
            fontSize: 15,
            fontWeight: 600,
          }}
        >
          {loading ? 'Ingresando…' : 'Ingresar'}
        </button>
      </form>
    </div>
  )
}
