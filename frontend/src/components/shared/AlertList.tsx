import { useAlerts, useAcknowledgeAlert, type AlertEvent } from '@/hooks/useKPI'
import { useAuthStore } from '@/store/authStore'

const ALERT_ICON: Record<string, string> = {
  warranty_expiry: '⚠️',
  maintenance_due: '🔧',
  stock_low: '📦',
}

interface Props {
  plantId: string
}

export function AlertList({ plantId }: Props) {
  const user = useAuthStore((s) => s.user)
  const { data: alerts, isLoading } = useAlerts(plantId)
  const acknowledge = useAcknowledgeAlert()

  const canAcknowledge = user?.role === 'administrator' || user?.role === 'technician'

  if (isLoading) return <div className="text-xs text-gray-400">Cargando alertas...</div>
  if (!alerts || alerts.length === 0) {
    return <div className="text-xs text-gray-400 italic">Sin alertas pendientes.</div>
  }

  return (
    <div className="flex flex-col gap-2">
      {alerts.map((alert: AlertEvent) => (
        <div
          key={alert.id}
          className="rounded-lg border border-amber-200 bg-amber-50 p-3"
        >
          <div className="flex items-start justify-between gap-2">
            <div className="flex items-center gap-1.5">
              <span>{ALERT_ICON[alert.alert_type] ?? '🔔'}</span>
              <span className="text-xs font-medium text-amber-800">{alert.alert_type.replace('_', ' ')}</span>
            </div>
            {canAcknowledge && !alert.acknowledged_at && (
              <button
                onClick={() => acknowledge.mutate(alert.id)}
                disabled={acknowledge.isPending}
                className="shrink-0 rounded bg-amber-600 px-2 py-0.5 text-xs text-white hover:bg-amber-700 disabled:opacity-50"
              >
                Visto
              </button>
            )}
          </div>
          <p className="mt-1 text-xs text-amber-900">{alert.message}</p>
          <p className="mt-1 text-xs text-amber-500">
            {new Date(alert.triggered_at).toLocaleString('es')}
          </p>
        </div>
      ))}
    </div>
  )
}
