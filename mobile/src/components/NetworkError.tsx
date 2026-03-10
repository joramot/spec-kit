import { Network } from '@capacitor/network'
import { useCallback } from 'react'

interface Props {
  onRetry: () => void
}

export function NetworkError({ onRetry }: Props) {
  const retry = useCallback(async () => {
    const status = await Network.getStatus()
    if (status.connected) {
      onRetry()
    }
  }, [onRetry])

  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-6 bg-gray-50 p-8 text-center">
      <div className="text-6xl">📡</div>
      <div>
        <h2 className="text-xl font-bold text-gray-800">Sin Conexión</h2>
        <p className="mt-2 text-sm text-gray-500">
          Esta aplicación requiere conexión a internet. Verifica tu red e intenta nuevamente.
        </p>
      </div>
      <button
        onClick={retry}
        className="rounded-lg bg-blue-600 px-6 py-3 font-medium text-white hover:bg-blue-700 active:bg-blue-800"
      >
        Reintentar
      </button>
    </div>
  )
}
