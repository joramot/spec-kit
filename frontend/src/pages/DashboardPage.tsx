import { AlertList } from '@/components/shared/AlertList'
import { ReliabilityChart } from '@/components/kpi/ReliabilityChart'
import { useDashboard, useReliability } from '@/hooks/useKPI'
import { useAuthStore } from '@/store/authStore'
import { Link } from 'react-router-dom'

function usePlantId() {
  const user = useAuthStore((s) => s.user)
  return user?.plant_id ?? ''
}

function defaultYear() {
  const y = new Date().getFullYear()
  return { from: `${y}-01-01`, to: `${y}-12-31` }
}

export function DashboardPage() {
  const plantId = usePlantId()
  const { data: dash } = useDashboard(plantId)
  const { from, to } = defaultYear()
  const { data: reliability } = useReliability(plantId, from, to)

  if (!plantId) return <div className="p-8 text-center text-gray-400">No plant assigned.</div>

  const wo = dash?.work_orders

  return (
    <div className="flex h-full gap-4 p-4">
      {/* Main content */}
      <div className="flex-1 space-y-4 overflow-y-auto">
        <h1 className="text-xl font-bold text-gray-800">Dashboard</h1>

        {/* KPI tiles */}
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
          <Tile label="Registradas" value={wo?.registered ?? '-'} color="bg-gray-100" />
          <Tile label="En Diagnóstico" value={wo?.in_diagnosis ?? '-'} color="bg-yellow-50" />
          <Tile label="En Ejecución" value={wo?.in_execution ?? '-'} color="bg-blue-50" />
          <Tile
            label="Completadas (período)"
            value={wo?.completed_this_period ?? '-'}
            color="bg-green-50"
          />
        </div>

        <div className="grid grid-cols-2 gap-4 md:grid-cols-3">
          <Tile
            label="Próx. Mantenimientos (30d)"
            value={dash?.upcoming_maintenance_30d ?? '-'}
            color="bg-orange-50"
          />
          <Tile
            label="Alertas Abiertas"
            value={dash?.open_alerts ?? '-'}
            color="bg-red-50"
          />
          <div className="rounded-xl border border-gray-200 bg-white p-4 text-center">
            <p className="text-xs text-gray-500 mb-2">Accesos Rápidos</p>
            <div className="flex flex-col gap-1">
              <Link to="/work-orders" className="text-sm text-blue-600 hover:underline">→ Órdenes de Trabajo</Link>
              <Link to="/maintenance" className="text-sm text-blue-600 hover:underline">→ Mantenimiento</Link>
              <Link to="/reports" className="text-sm text-blue-600 hover:underline">→ Reportes</Link>
            </div>
          </div>
        </div>

        {/* Reliability chart */}
        <div className="rounded-xl border border-gray-200 bg-white p-4">
          <h2 className="mb-3 text-sm font-semibold text-gray-700">Confiabilidad por Activo (año)</h2>
          <ReliabilityChart assets={reliability?.assets ?? []} />
        </div>
      </div>

      {/* Alert sidebar */}
      <div className="w-72 shrink-0 space-y-3 overflow-y-auto rounded-xl border border-gray-200 bg-white p-4">
        <h2 className="text-sm font-semibold text-gray-700">Alertas Activas</h2>
        <AlertList plantId={plantId} />
      </div>
    </div>
  )
}

function Tile({ label, value, color }: { label: string; value: number | string; color: string }) {
  return (
    <div className={`rounded-xl border border-gray-200 p-4 text-center ${color}`}>
      <p className="text-2xl font-bold text-gray-800">{value}</p>
      <p className="mt-1 text-xs text-gray-500">{label}</p>
    </div>
  )
}
