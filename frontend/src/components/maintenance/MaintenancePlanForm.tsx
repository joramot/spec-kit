import { useState } from 'react'
import { useMutateMaintenancePlan } from '@/hooks/useMaintenancePlans'

interface Props {
  assetId: string
  onClose: () => void
}

type TriggerType = 'time' | 'usage' | 'condition'

export function MaintenancePlanForm({ assetId, onClose }: Props) {
  const create = useMutateMaintenancePlan(assetId)
  const [form, setForm] = useState({
    name: '',
    trigger_type: 'time' as TriggerType,
    trigger_interval_days: '',
    trigger_interval_hours: '',
    condition_description: '',
  })

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    const body: Record<string, unknown> = {
      name: form.name,
      trigger_type: form.trigger_type,
    }
    if (form.trigger_type === 'time') body.trigger_interval_days = Number(form.trigger_interval_days)
    if (form.trigger_type === 'usage') body.trigger_interval_hours = Number(form.trigger_interval_hours)
    if (form.trigger_type === 'condition') body.condition_description = form.condition_description
    await create.mutateAsync(body)
    onClose()
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
      <div className="w-full max-w-md rounded-xl bg-white p-6 shadow-xl">
        <h2 className="mb-4 text-lg font-semibold text-gray-800">Nuevo Plan de Mantenimiento</h2>
        <form onSubmit={submit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Nombre</label>
            <input
              required
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Tipo de Disparador</label>
            <div className="mt-1 flex gap-3">
              {(['time', 'usage', 'condition'] as TriggerType[]).map((t) => (
                <label key={t} className="flex items-center gap-1.5 text-sm">
                  <input
                    type="radio"
                    name="trigger_type"
                    value={t}
                    checked={form.trigger_type === t}
                    onChange={() => setForm({ ...form, trigger_type: t })}
                  />
                  {t === 'time' ? 'Tiempo' : t === 'usage' ? 'Uso' : 'Condición'}
                </label>
              ))}
            </div>
          </div>

          {form.trigger_type === 'time' && (
            <div>
              <label className="block text-sm font-medium text-gray-700">Intervalo (días)</label>
              <input
                required
                type="number"
                min={1}
                value={form.trigger_interval_days}
                onChange={(e) => setForm({ ...form, trigger_interval_days: e.target.value })}
                className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
              />
            </div>
          )}

          {form.trigger_type === 'usage' && (
            <div>
              <label className="block text-sm font-medium text-gray-700">Intervalo (horas de uso)</label>
              <input
                required
                type="number"
                min={1}
                value={form.trigger_interval_hours}
                onChange={(e) => setForm({ ...form, trigger_interval_hours: e.target.value })}
                className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
              />
            </div>
          )}

          {form.trigger_type === 'condition' && (
            <div>
              <label className="block text-sm font-medium text-gray-700">Descripción de Condición</label>
              <textarea
                required
                rows={3}
                value={form.condition_description}
                onChange={(e) => setForm({ ...form, condition_description: e.target.value })}
                className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
              />
            </div>
          )}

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
              disabled={create.isPending}
              className="rounded bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
            >
              {create.isPending ? 'Creando...' : 'Crear Plan'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
