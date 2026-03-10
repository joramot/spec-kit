import { useState } from 'react'
import { MaintenancePlanForm } from '@/components/maintenance/MaintenancePlanForm'
import { MaintenanceGantt } from '@/components/maintenance/MaintenanceGantt'
import { useMaintenancePlans, useMaintenanceSchedule, useGenerateFromPlan } from '@/hooks/useMaintenancePlans'
import { useAuthStore } from '@/store/authStore'

function usePlantId() {
  const user = useAuthStore((s) => s.user)
  return user?.plant_id ?? ''
}

// Default: current year window
function defaultDateRange() {
  const now = new Date()
  const year = now.getFullYear()
  return {
    from: `${year}-01-01`,
    to: `${year}-12-31`,
  }
}

export function MaintenancePage() {
  const plantId = usePlantId()
  const [selectedAssetId, setSelectedAssetId] = useState<string>('')
  const [showForm, setShowForm] = useState(false)
  const { from, to } = defaultDateRange()

  const { data: plans } = useMaintenancePlans(selectedAssetId || undefined)
  const { data: schedule, isLoading } = useMaintenanceSchedule(plantId, from, to, selectedAssetId || undefined)
  const generateFromPlan = useGenerateFromPlan()

  if (!plantId) {
    return <div className="p-8 text-center text-gray-500">No plant assigned.</div>
  }

  return (
    <div className="flex h-full flex-col gap-4 p-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-bold text-gray-800">Mantenimiento Preventivo</h1>
        <div className="flex gap-2">
          <input
            value={selectedAssetId}
            onChange={(e) => setSelectedAssetId(e.target.value)}
            placeholder="Filtrar por ID de activo..."
            className="rounded border border-gray-300 px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          {selectedAssetId && (
            <button
              onClick={() => setShowForm(true)}
              className="rounded bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-700"
            >
              + Nuevo Plan
            </button>
          )}
        </div>
      </div>

      {/* Plans list for selected asset */}
      {selectedAssetId && plans && plans.length > 0 && (
        <div className="rounded-lg border border-gray-200 bg-white p-4">
          <h2 className="mb-2 text-sm font-semibold text-gray-700">
            Planes del activo ({plans.length})
          </h2>
          <div className="divide-y divide-gray-100">
            {plans.map((plan) => (
              <div key={plan.id} className="flex items-center justify-between py-2 text-sm">
                <div>
                  <span className="font-medium text-gray-800">{plan.name}</span>
                  <span className="ml-2 text-xs text-gray-500">
                    {plan.trigger_type === 'time'
                      ? `Cada ${plan.trigger_interval_days}d`
                      : plan.trigger_type === 'usage'
                      ? `Cada ${plan.trigger_interval_hours}h`
                      : 'Condición'}
                  </span>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-xs text-gray-400">
                    Próximo: {plan.next_due_date ?? 'N/A'}
                  </span>
                  <span
                    className={`rounded px-2 py-0.5 text-xs font-medium ${
                      plan.active
                        ? 'bg-green-100 text-green-700'
                        : 'bg-gray-100 text-gray-500'
                    }`}
                  >
                    {plan.active ? 'Activo' : 'Inactivo'}
                  </span>
                  <button
                    onClick={() => generateFromPlan.mutate(plan.id)}
                    disabled={generateFromPlan.isPending || !plan.active}
                    className="rounded bg-orange-600 px-2 py-0.5 text-xs text-white hover:bg-orange-700 disabled:opacity-40"
                  >
                    Generar OT
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Gantt */}
      <div className="flex-1 rounded-lg border border-gray-200 bg-white p-4">
        <h2 className="mb-3 text-sm font-semibold text-gray-700">
          Cronograma {from.slice(0, 4)} — Vista Gantt
        </h2>
        {isLoading ? (
          <div className="text-center text-gray-400">Cargando cronograma...</div>
        ) : (
          <MaintenanceGantt entries={schedule ?? []} />
        )}
      </div>

      {showForm && selectedAssetId && (
        <MaintenancePlanForm assetId={selectedAssetId} onClose={() => setShowForm(false)} />
      )}
    </div>
  )
}
