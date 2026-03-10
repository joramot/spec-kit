import { Link, Outlet, useLocation } from 'react-router-dom'
import { useAuthStore } from '../../store/authStore'

const navItems = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/assets', label: 'Activos' },
  { to: '/work-orders', label: 'Órdenes de Trabajo' },
  { to: '/maintenance', label: 'Mantenimiento' },
  { to: '/reports', label: 'Reportes' },
]

export function Layout() {
  const { user, logout } = useAuthStore()
  const location = useLocation()

  return (
    <div style={{ display: 'flex', height: '100vh', fontFamily: 'system-ui, sans-serif' }}>
      {/* Sidebar */}
      <nav
        style={{
          width: 220,
          background: '#1e293b',
          color: '#f1f5f9',
          display: 'flex',
          flexDirection: 'column',
          padding: '24px 0',
          flexShrink: 0,
        }}
      >
        <div style={{ padding: '0 20px 24px', fontWeight: 700, fontSize: 18 }}>EAM</div>
        {navItems.map(item => (
          <Link
            key={item.to}
            to={item.to}
            style={{
              padding: '10px 20px',
              color: location.pathname.startsWith(item.to) ? '#38bdf8' : '#cbd5e1',
              textDecoration: 'none',
              fontWeight: location.pathname.startsWith(item.to) ? 600 : 400,
            }}
          >
            {item.label}
          </Link>
        ))}
        <div style={{ marginTop: 'auto', padding: '16px 20px', fontSize: 13, color: '#94a3b8' }}>
          <div>{user?.full_name}</div>
          <div style={{ textTransform: 'capitalize', marginBottom: 8 }}>{user?.role}</div>
          <button
            onClick={logout}
            style={{
              background: 'none',
              border: '1px solid #475569',
              color: '#94a3b8',
              borderRadius: 4,
              padding: '4px 10px',
              cursor: 'pointer',
            }}
          >
            Salir
          </button>
        </div>
      </nav>

      {/* Main content */}
      <main style={{ flex: 1, overflow: 'auto', padding: 24, background: '#f8fafc' }}>
        <Outlet />
      </main>
    </div>
  )
}
