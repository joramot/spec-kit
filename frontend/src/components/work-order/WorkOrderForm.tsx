import { useState } from 'react'
import { useCreateWO } from '@/hooks/useWorkOrders'

interface Props {
  plantId: string
  onClose: () => void
}

export function WorkOrderForm({ plantId, onClose }: Props) {
  const createWO = useCreateWO(plantId)
  const [form, setForm] = useState({
    asset_id: '',
    title: '',
    description: '',
    impact: 3,
    probability: 3,
    reported_at: new Date().toISOString(),
  })

  const priority = form.impact * form.probability

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    await createWO.mutateAsync(form)
    onClose()
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
      <div className="w-full max-w-lg rounded-xl bg-white p-6 shadow-xl">
        <h2 className="mb-4 text-lg font-semibold text-gray-800">Nueva Orden de Trabajo Correctiva</h2>
        <form onSubmit={submit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">ID de Activo</label>
            <input
              required
              value={form.asset_id}
              onChange={(e) => setForm({ ...form, asset_id: e.target.value })}
              placeholder="UUID del activo"
              className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Título</label>
            <input
              required
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
              className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Descripción</label>
            <textarea
              required
              rows={3}
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Impacto: <span className="font-bold text-blue-600">{form.impact}</span>
              </label>
              <input
                type="range"
                min={1}
                max={5}
                value={form.impact}
                onChange={(e) => setForm({ ...form, impact: Number(e.target.value) })}
                className="mt-1 w-full"
              />
              <div className="flex justify-between text-xs text-gray-400">
                <span>1</span><span>5</span>
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Probabilidad: <span className="font-bold text-blue-600">{form.probability}</span>
              </label>
              <input
                type="range"
                min={1}
                max={5}
                value={form.probability}
                onChange={(e) => setForm({ ...form, probability: Number(e.target.value) })}
                className="mt-1 w-full"
              />
              <div className="flex justify-between text-xs text-gray-400">
                <span>1</span><span>5</span>
              </div>
            </div>
          </div>
          <div className="rounded-lg bg-gray-50 p-3 text-center">
            <span className="text-sm text-gray-600">Prioridad calculada: </span>
            <span
              className={`text-lg font-bold ${
                priority >= 20 ? 'text-red-600' : priority >= 12 ? 'text-orange-600' : 'text-yellow-600'
              }`}
            >
              {priority}
            </span>
            <span className="ml-1 text-xs text-gray-400">/ 25</span>
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="rounded border border-gray-300 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
            >
              Cancelar
            </button>
            <button
              type="submit"
              disabled={createWO.isPending}
              className="rounded bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
            >
              {createWO.isPending ? 'Creando...' : 'Crear OT'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
