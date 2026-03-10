import { Nfc, type NfcTag } from '@capawesome-team/capacitor-nfc'
import { useCallback, useEffect, useState } from 'react'

const API_BASE = import.meta.env.VITE_API_URL ?? '/api/v1'

interface AssetSummary {
  id: string
  tag: string
  name: string
  status: string
  next_maintenance: string | null
  open_work_orders: number
}

async function fetchAssetQrData(assetId: string): Promise<AssetSummary> {
  const stored = localStorage.getItem('eam-auth')
  const token = stored ? JSON.parse(stored)?.state?.token : null
  const res = await fetch(`${API_BASE}/assets/${assetId}/qr-data`, {
    headers: { Authorization: `Bearer ${token ?? ''}` },
  })
  if (!res.ok) throw new Error('Asset not found')
  return res.json()
}

function extractAssetIdFromNdefTag(tag: NfcTag): string | null {
  const records = tag.message?.records ?? []
  for (const record of records) {
    if (record.recordType === 'text' && record.data) {
      const text = new TextDecoder().decode(new Uint8Array(record.data))
      const uuidMatch = text.match(
        /[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i,
      )
      if (uuidMatch) return uuidMatch[0]
    }
  }
  return null
}

export function useNFC() {
  const [asset, setAsset] = useState<AssetSummary | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [listening, setListening] = useState(false)

  const startListening = useCallback(async () => {
    setError(null)
    setAsset(null)
    setListening(true)
    try {
      await Nfc.addListener('nfcTagScanned', async event => {
        const assetId = extractAssetIdFromNdefTag(event.nfcTag)
        if (!assetId) {
          setError('La etiqueta NFC no contiene un ID de activo válido.')
          return
        }
        try {
          const data = await fetchAssetQrData(assetId)
          setAsset(data)
        } catch {
          setError('No se pudo encontrar el activo referenciado en la etiqueta NFC.')
        }
      })
      await Nfc.startScanSession()
    } catch {
      setListening(false)
      setError('Error al iniciar la lectura NFC. Verifica que NFC esté habilitado.')
    }
  }, [])

  const stopListening = useCallback(async () => {
    await Nfc.removeAllListeners()
    await Nfc.stopScanSession()
    setListening(false)
  }, [])

  useEffect(() => {
    return () => {
      stopListening()
    }
  }, [stopListening])

  return { asset, error, listening, startListening, stopListening }
}
