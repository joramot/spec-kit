import { BarcodeScanner } from '@capacitor-community/barcode-scanner'
import { useState } from 'react'

interface AssetSummary {
  id: string
  tag: string
  name: string
  status: string
  next_maintenance: string | null
  open_work_orders: number
}

const API_BASE = import.meta.env.VITE_API_URL ?? '/api/v1'

async function fetchAssetQrData(assetId: string): Promise<AssetSummary> {
  const stored = localStorage.getItem('eam-auth')
  const token = stored ? JSON.parse(stored)?.state?.token : null
  const res = await fetch(`${API_BASE}/assets/${assetId}/qr-data`, {
    headers: { Authorization: `Bearer ${token ?? ''}` },
  })
  if (!res.ok) throw new Error('Asset not found')
  return res.json()
}

export function ScanPage() {
  const [asset, setAsset] = useState<AssetSummary | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [scanning, setScanning] = useState(false)

  const startScan = async () => {
    setError(null)
    setAsset(null)
    setScanning(true)
    try {
      await BarcodeScanner.checkPermission({ force: true })
      await BarcodeScanner.hideBackground()
      const result = await BarcodeScanner.startScan()
      await BarcodeScanner.showBackground()
      setScanning(false)

      if (!result.hasContent) {
        setError('No se detectó contenido en el código escaneado.')
        return
      }
      // Expect scanned value to be either a UUID or a URL ending in UUID
      const content = result.content.trim()
      const uuidMatch = content.match(
        /[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i,
      )
      if (!uuidMatch) {
        setError('El código no contiene un ID de activo válido.')
        return
      }
      const data = await fetchAssetQrData(uuidMatch[0])
      setAsset(data)
    } catch (err) {
      await BarcodeScanner.showBackground()
      setScanning(false)
      setError('Error al escanear. Verifica los permisos de cámara.')
      console.error(err)
    }
  }

  return (
    <div style={{ padding: 24, fontFamily: 'system-ui, sans-serif' }}>
      <h2 style={{ marginBottom: 16 }}>Escanear Activo</h2>

      <button
        onClick={startScan}
        disabled={scanning}
        style={{
          padding: '10px 24px',
          background: scanning ? '#93c5fd' : '#2563eb',
          color: 'white',
          border: 'none',
          borderRadius: 6,
          fontSize: 15,
          cursor: scanning ? 'not-allowed' : 'pointer',
          marginBottom: 20,
        }}
      >
        {scanning ? 'Escaneando…' : '📷 Escanear QR'}
      </button>

      {error && (
        <div style={{ background: '#fef2f2', color: '#b91c1c', padding: 12, borderRadius: 6, marginBottom: 16 }}>
          {error}
        </div>
      )}

      {asset && (
        <div style={{ background: 'white', borderRadius: 8, padding: 20, boxShadow: '0 1px 4px rgba(0,0,0,0.1)' }}>
          <h3 style={{ marginBottom: 12 }}>{asset.tag} — {asset.name}</h3>
          <dl style={{ display: 'grid', gridTemplateColumns: '160px 1fr', gap: '6px 12px', fontSize: 14 }}>
            <dt style={{ color: '#6b7280' }}>Estado</dt>
            <dd style={{ color: asset.status === 'Activo' ? '#166534' : '#991b1b', fontWeight: 600 }}>
              {asset.status}
            </dd>
            <dt style={{ color: '#6b7280' }}>Próx. mantenimiento</dt>
            <dd>{asset.next_maintenance ?? '—'}</dd>
            <dt style={{ color: '#6b7280' }}>OTs abiertas</dt>
            <dd>{asset.open_work_orders}</dd>
          </dl>
        </div>
      )}
    </div>
  )
}
