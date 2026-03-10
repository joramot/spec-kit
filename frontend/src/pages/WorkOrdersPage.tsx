import { useState } from 'react'
import { WorkOrderBoard } from '@/components/work-order/WorkOrderBoard'
import { WorkOrderForm } from '@/components/work-order/WorkOrderForm'
import {
  useWorkOrders,
  useWorkOrder,
  useAddFailureMode,
  useAddLaborEntry,
  useConsumeSpare,
} from '@/hooks/useWorkOrders'
import { useAuthStore } from '@/store/authStore'

// Hardcoded plantId from user context — in production derive from user.plant_id or route param
function usePlantId() {
  const user = useAuthStore((s) => s.user)
  return user?.plant_id ?? ''
}

export function WorkOrdersPage() {
  const plantId = usePlantId()
  const [selectedId, setSelectedId] = useState<string | undefined>()
  const [showForm, setShowForm] = useState(false)

  const { data, isLoading } = useWorkOrders(plantId)
  const { data: detail } = useWorkOrder(selectedId)
  const addFM = useAddFailureMode(selectedId ?? '')
  const addLabor = useAddLaborEntry(selectedId ?? '')
  const consumeSpare = useConsumeSpare(selectedId ?? '')

  const [fmDesc, setFmDesc] = useState('')
  const [laborHours, setLaborHours] = useState('')
  const [laborRate, setLaborRate] = useState('')
  const [laborDate, setLaborDate] = useState('')
  const [spareId, setSpareId] = useState('')
  const [spareQty, setSpareQty] = useState('')

  if (!plantId) {
    return (
      <div className="p-8 text-center text-gray-500">
        No se encontró la planta asignada. Contacte al administrador.
      </div>
    )
  }

  return (
    <div className="flex h-full gap-4 p-4">
      {/* Board */}
      <div className="flex-1 overflow-auto">
        <div className="mb-4 flex items-center justify-between">
          <h1 className="text-xl font-bold text-gray-800">Órdenes de Trabajo</h1>
          <button
            onClick={() => setShowForm(true)}
            className="rounded bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
          >
            + Nueva OT Correctiva
          </button>
        </div>
        {isLoading ? (
          <p className="text-gray-500">Cargando...</p>
        ) : (
          <WorkOrderBoard
            workOrders={data?.items ?? []}
            onSelectWO={setSelectedId}
            selectedId={selectedId}
          />
        )}
      </div>

      {/* Side panel */}
      {detail && (
        <div className="w-80 shrink-0 overflow-y-auto rounded-xl border border-gray-200 bg-white p-4 shadow-sm">
          <div className="mb-3 flex items-start justify-between">
            <div>
              <p className="font-mono text-xs text-gray-400">{detail.number}</p>
              <h2 className="text-base font-semibold text-gray-800">{detail.title}</h2>
            </div>
            <button onClick={() => setSelectedId(undefined)} className="text-gray-400 hover:text-gray-600">
              ×
            </button>
          </div>

          <div className="mb-3 text-sm text-gray-600">
            <p>Estado: <strong>{detail.status}</strong></p>
            <p>Prioridad: <strong>{detail.priority ?? '-'}</strong></p>
            <p>Activo: <strong>{detail.asset?.tag}</strong></p>
          </div>

          {/* Steps */}
          {detail.steps.length > 0 && (
            <div className="mb-3">
              <p className="mb-1 text-xs font-semibold text-gray-500 uppercase">Pasos</p>
              {detail.steps.map((s) => (
                <div key={s.id} className="flex items-center gap-2 text-sm">
                  <span className={s.completed ? 'text-green-500' : 'text-gray-400'}>
                    {s.completed ? '✓' : '○'}
                  </span>
                  <span className={s.completed ? 'line-through text-gray-400' : ''}>{s.description}</span>
                </div>
              ))}
            </div>
          )}

          {/* Failure modes */}
          <div className="mb-3">
            <p className="mb-1 text-xs font-semibold text-gray-500 uppercase">Modos de Falla</p>
            {detail.failure_modes.map((fm) => (
              <div key={fm.id} className="rounded bg-red-50 p-2 text-xs text-red-700 mb-1">
                {fm.description}
                {fm.root_cause && <p className="mt-0.5 text-red-500">Causa: {fm.root_cause}</p>}
              </div>
            ))}
            <div className="flex gap-1 mt-1">
              <input
                value={fmDesc}
                onChange={(e) => setFmDesc(e.target.value)}
                placeholder="Descripción del fallo"
                className="flex-1 rounded border border-gray-300 px-2 py-1 text-xs"
              />
              <button
                onClick={async () => {
                  if (!fmDesc) return
                  await addFM.mutateAsync({ description: fmDesc })
                  setFmDesc('')
                }}
                className="rounded bg-red-600 px-2 py-1 text-xs text-white hover:bg-red-700"
              >
                +
              </button>
            </div>
          </div>

          {/* Labor */}
          <div className="mb-3">
            <p className="mb-1 text-xs font-semibold text-gray-500 uppercase">Horas Trabajo</p>
            {detail.labor_entries.map((le) => (
              <div key={le.id} className="text-xs text-gray-600">
                {le.hours}h @ ${le.hourly_rate}/h — {le.date}
              </div>
            ))}
            <div className="mt-1 grid grid-cols-3 gap-1">
              <input
                value={laborHours}
                onChange={(e) => setLaborHours(e.target.value)}
                placeholder="Hrs"
                type="number"
                className="rounded border border-gray-300 px-2 py-1 text-xs"
              />
              <input
                value={laborRate}
                onChange={(e) => setLaborRate(e.target.value)}
                placeholder="Tarifa"
                type="number"
                className="rounded border border-gray-300 px-2 py-1 text-xs"
              />
              <input
                value={laborDate}
                onChange={(e) => setLaborDate(e.target.value)}
                type="date"
                className="rounded border border-gray-300 px-2 py-1 text-xs"
              />
            </div>
            <button
              onClick={async () => {
                if (!laborHours || !laborDate) return
                await addLabor.mutateAsync({
                  hours: Number(laborHours),
                  hourly_rate: Number(laborRate),
                  date: laborDate,
                })
                setLaborHours('')
                setLaborRate('')
                setLaborDate('')
              }}
              className="mt-1 w-full rounded bg-gray-700 py-1 text-xs text-white hover:bg-gray-800"
            >
              Agregar Horas
            </button>
          </div>

          {/* Spare parts */}
          <div className="mb-3">
            <p className="mb-1 text-xs font-semibold text-gray-500 uppercase">Repuestos Consumidos</p>
            {detail.spare_part_usages.map((u) => (
              <div key={u.id} className="text-xs text-gray-600">
                {u.quantity} × ${u.unit_cost_at_use}
              </div>
            ))}
            <div className="mt-1 flex gap-1">
              <input
                value={spareId}
                onChange={(e) => setSpareId(e.target.value)}
                placeholder="ID Repuesto"
                className="flex-1 rounded border border-gray-300 px-2 py-1 text-xs"
              />
              <input
                value={spareQty}
                onChange={(e) => setSpareQty(e.target.value)}
                placeholder="Cant."
                type="number"
                className="w-16 rounded border border-gray-300 px-2 py-1 text-xs"
              />
              <button
                onClick={async () => {
                  if (!spareId || !spareQty) return
                  await consumeSpare.mutateAsync({ repuesto_id: spareId, quantity: Number(spareQty) })
                  setSpareId('')
                  setSpareQty('')
                }}
                className="rounded bg-orange-600 px-2 py-1 text-xs text-white hover:bg-orange-700"
              >
                +
              </button>
            </div>
          </div>
        </div>
      )}

      {showForm && <WorkOrderForm plantId={plantId} onClose={() => setShowForm(false)} />}
    </div>
  )
}
