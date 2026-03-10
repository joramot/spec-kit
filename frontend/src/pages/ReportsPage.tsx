import { useState } from 'react'
import { useCostReport } from '@/hooks/useKPI'
import { useAuthStore } from '@/store/authStore'

function usePlantId() {
  const user = useAuthStore((s) => s.user)
  return user?.plant_id ?? ''
}

function defaultDates() {
  const now = new Date()
  const to = now.toISOString().slice(0, 10)
  const from = new Date(now.getFullYear(), 0, 1).toISOString().slice(0, 10)
  return { from, to }
}

export function ReportsPage() {
  const plantId = usePlantId()
  const { from: defaultFrom, to: defaultTo } = defaultDates()
  const [dateFrom, setDateFrom] = useState(defaultFrom)
  const [dateTo, setDateTo] = useState(defaultTo)
  const [assetId, setAssetId] = useState('')

  const { data: report, isLoading } = useCostReport(
    plantId,
    dateFrom,
    dateTo,
    assetId || undefined,
  )

  const downloadCsv = () => {
    const params = new URLSearchParams({
      date_from: dateFrom,
      date_to: dateTo,
      format: 'csv',
    })
    if (assetId) params.set('asset_id', assetId)
    window.open(`/api/v1/plants/${plantId}/reports/costs?${params}`, '_blank')
  }

  if (!plantId) return <div className="p-8 text-center text-gray-400">No plant assigned.</div>

  return (
    <div className="p-4 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-bold text-gray-800">Reporte de Costos</h1>
        <button
          onClick={downloadCsv}
          className="rounded bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700"
        >
          Descargar CSV
        </button>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-3">
        <div>
          <label className="block text-xs text-gray-500 mb-0.5">Desde</label>
          <input
            type="date"
            value={dateFrom}
            onChange={(e) => setDateFrom(e.target.value)}
            className="rounded border border-gray-300 px-3 py-1.5 text-sm"
          />
        </div>
        <div>
          <label className="block text-xs text-gray-500 mb-0.5">Hasta</label>
          <input
            type="date"
            value={dateTo}
            onChange={(e) => setDateTo(e.target.value)}
            className="rounded border border-gray-300 px-3 py-1.5 text-sm"
          />
        </div>
        <div>
          <label className="block text-xs text-gray-500 mb-0.5">Activo (opcional)</label>
          <input
            value={assetId}
            onChange={(e) => setAssetId(e.target.value)}
            placeholder="UUID del activo"
            className="rounded border border-gray-300 px-3 py-1.5 text-sm w-64"
          />
        </div>
      </div>

      {/* Table */}
      <div className="rounded-xl border border-gray-200 bg-white overflow-hidden">
        {isLoading ? (
          <div className="p-8 text-center text-gray-400">Calculando costos...</div>
        ) : report ? (
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-xs text-gray-500 uppercase">
              <tr>
                <th className="px-4 py-3 text-left">Activo</th>
                <th className="px-4 py-3 text-right">Costo M.O.</th>
                <th className="px-4 py-3 text-right">Costo Repuestos</th>
                <th className="px-4 py-3 text-right">Total</th>
                <th className="px-4 py-3 text-right">OTs</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {report.assets.map((row) => (
                <tr key={row.asset_id} className="hover:bg-gray-50">
                  <td className="px-4 py-3">
                    <p className="font-medium text-gray-800">{row.asset_tag}</p>
                    <p className="text-xs text-gray-400">{row.asset_name}</p>
                  </td>
                  <td className="px-4 py-3 text-right text-gray-700">
                    ${row.labor_cost.toLocaleString('es', { minimumFractionDigits: 2 })}
                  </td>
                  <td className="px-4 py-3 text-right text-gray-700">
                    ${row.spare_parts_cost.toLocaleString('es', { minimumFractionDigits: 2 })}
                  </td>
                  <td className="px-4 py-3 text-right font-semibold text-gray-900">
                    ${row.total_cost.toLocaleString('es', { minimumFractionDigits: 2 })}
                  </td>
                  <td className="px-4 py-3 text-right text-gray-600">{row.work_order_count}</td>
                </tr>
              ))}
              {/* Grand total row */}
              <tr className="bg-gray-50 font-semibold">
                <td className="px-4 py-3 text-gray-700">TOTAL</td>
                <td colSpan={2} />
                <td className="px-4 py-3 text-right text-gray-900">
                  ${report.total_cost.toLocaleString('es', { minimumFractionDigits: 2 })}
                </td>
                <td />
              </tr>
            </tbody>
          </table>
        ) : (
          <div className="p-8 text-center text-gray-400">
            Seleccione un rango de fechas para generar el reporte.
          </div>
        )}
      </div>
    </div>
  )
}
