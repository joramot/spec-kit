import { Network } from '@capacitor/network'
import { useEffect, useState } from 'react'
import { NetworkError } from './components/NetworkError'
import { ScanPage } from './pages/ScanPage'
import { useNFC } from './hooks/useNFC'

export default function App() {
  const [isOnline, setIsOnline] = useState(true)
  const { asset: nfcAsset, error: nfcError, listening, startListening, stopListening } = useNFC()

  useEffect(() => {
    // Check initial connectivity status
    Network.getStatus().then((s) => setIsOnline(s.connected))

    // Subscribe to network status changes
    const listener = Network.addListener('networkStatusChange', (status) => {
      setIsOnline(status.connected)
    })

    return () => {
      listener.then((h) => h.remove())
    }
  }, [])

  if (!isOnline) {
    return <NetworkError onRetry={() => Network.getStatus().then((s) => setIsOnline(s.connected))} />
  }

  return (
    <div style={{ fontFamily: 'system-ui, sans-serif', minHeight: '100vh', background: '#f9fafb' }}>
      {/* NFC section */}
      <div style={{ padding: '16px 24px', borderBottom: '1px solid #e5e7eb', background: 'white' }}>
        <h1 style={{ fontSize: 18, fontWeight: 700, margin: 0 }}>EAM Mobile</h1>
      </div>

      <div style={{ padding: 24, display: 'flex', flexDirection: 'column', gap: 24 }}>
        {/* NFC panel */}
        <div style={{ background: 'white', borderRadius: 12, padding: 16, boxShadow: '0 1px 4px rgba(0,0,0,0.08)' }}>
          <h2 style={{ fontSize: 15, fontWeight: 600, marginBottom: 12 }}>Lectura NFC</h2>
          <button
            onClick={listening ? stopListening : startListening}
            style={{
              padding: '10px 20px',
              background: listening ? '#dc2626' : '#2563eb',
              color: 'white',
              border: 'none',
              borderRadius: 8,
              fontSize: 14,
              cursor: 'pointer',
            }}
          >
            {listening ? '⏹ Detener NFC' : '📡 Leer Etiqueta NFC'}
          </button>
          {nfcError && (
            <p style={{ color: '#b91c1c', fontSize: 13, marginTop: 8 }}>{nfcError}</p>
          )}
          {nfcAsset && (
            <div style={{ marginTop: 12, padding: 12, background: '#f0fdf4', borderRadius: 8 }}>
              <p style={{ fontWeight: 600 }}>{nfcAsset.tag} — {nfcAsset.name}</p>
              <p style={{ fontSize: 13, color: '#6b7280' }}>Estado: {nfcAsset.status}</p>
              <p style={{ fontSize: 13, color: '#6b7280' }}>OTs: {nfcAsset.open_work_orders}</p>
            </div>
          )}
        </div>

        {/* QR scan section */}
        <ScanPage />
      </div>
    </div>
  )
}
