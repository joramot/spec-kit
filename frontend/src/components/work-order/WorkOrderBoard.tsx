import type { WorkOrderSummary } from '@/hooks/useWorkOrders'
import { useTransitionWO } from '@/hooks/useWorkOrders'

const COLUMNS = [
  { key: 'registered', label: 'Registrado' },
  { key: 'in_diagnosis', label: 'En Diagnóstico' },
  { key: 'in_execution', label: 'En Ejecución' },
  { key: 'completed', label: 'Completado' },
] as const

const NEXT_STATUS: Record<string, string> = {
  registered: 'in_diagnosis',
  in_diagnosis: 'in_execution',
  in_execution: 'completed',
  completed: 'closed',
}

const PRIORITY_COLOR = (p: number | null) => {
  if (!p) return 'bg-gray-100 text-gray-600'
  if (p >= 20) return 'bg-red-100 text-red-700'
  if (p >= 12) return 'bg-orange-100 text-orange-700'
  return 'bg-yellow-100 text-yellow-700'
}

interface Props {
  workOrders: WorkOrderSummary[]
  onSelectWO: (id: string) => void
  selectedId?: string
}

export function WorkOrderBoard({ workOrders, onSelectWO, selectedId }: Props) {
  const transitionWO = useTransitionWO()

  const byStatus = (s: string) => workOrders.filter((wo) => wo.status === s)

  const advance = (wo: WorkOrderSummary) => {
    const next = NEXT_STATUS[wo.status]
    if (!next) return
    transitionWO.mutate({ woId: wo.id, targetStatus: next })
  }

  return (
    <div className="flex gap-4 overflow-x-auto pb-4">
      {COLUMNS.map(({ key, label }) => (
        <div key={key} className="min-w-[220px] flex-1">
          <div className="mb-2 flex items-center justify-between">
            <h3 className="text-sm font-semibold text-gray-700">{label}</h3>
            <span className="rounded-full bg-gray-200 px-2 py-0.5 text-xs text-gray-600">
              {byStatus(key).length}
            </span>
          </div>
          <div className="flex flex-col gap-2">
            {byStatus(key).map((wo) => (
              <div
                key={wo.id}
                onClick={() => onSelectWO(wo.id)}
                className={`cursor-pointer rounded-lg border p-3 shadow-sm transition-colors hover:border-blue-400 ${
                  selectedId === wo.id ? 'border-blue-500 bg-blue-50' : 'border-gray-200 bg-white'
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <span className="text-xs font-mono text-gray-500">{wo.number}</span>
                  <span
                    className={`shrink-0 rounded px-1.5 py-0.5 text-xs font-medium ${PRIORITY_COLOR(wo.priority)}`}
                  >
                    P{wo.priority ?? '-'}
                  </span>
                </div>
                <p className="mt-1 text-sm font-medium text-gray-800 line-clamp-2">{wo.title}</p>
                {wo.asset && (
                  <p className="mt-1 text-xs text-gray-500">
                    {wo.asset.tag} · {wo.asset.name}
                  </p>
                )}
                <p className="mt-1 text-xs text-gray-400">
                  {new Date(wo.reported_at).toLocaleDateString('es')}
                </p>
                {NEXT_STATUS[key] && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      advance(wo)
                    }}
                    className="mt-2 w-full rounded bg-blue-600 py-1 text-xs font-medium text-white hover:bg-blue-700"
                  >
                    Avanzar →
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
