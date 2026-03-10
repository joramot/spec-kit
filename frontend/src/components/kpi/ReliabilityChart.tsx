import type { AssetReliability } from '@/hooks/useKPI'

interface Props {
  assets: AssetReliability[]
}

// Simple pure-CSS grouped bar chart — no chart library dependency required.
// Each asset gets two bars: MTBF (blue) and MTTR (red), normalized to the max value.
export function ReliabilityChart({ assets }: Props) {
  if (assets.length === 0) {
    return (
      <div className="flex h-32 items-center justify-center text-sm text-gray-400">
        No hay datos suficientes (se requieren ≥ 3 fallas por activo).
      </div>
    )
  }

  const maxHours = Math.max(...assets.flatMap((a) => [a.mtbf_hours, a.mttr_hours]), 1)

  return (
    <div className="overflow-x-auto">
      <div className="flex min-w-[600px] items-end gap-6 px-4 pb-2" style={{ height: 200 }}>
        {assets.map((asset) => {
          const mtbfPct = (asset.mtbf_hours / maxHours) * 100
          const mttrPct = (asset.mttr_hours / maxHours) * 100
          return (
            <div key={asset.asset_id} className="flex flex-1 flex-col items-center gap-1">
              {/* Bars */}
              <div className="flex w-full items-end gap-1" style={{ height: 160 }}>
                <div className="relative flex-1 group">
                  <div
                    className="w-full rounded-t bg-blue-500"
                    style={{ height: `${mtbfPct}%` }}
                  />
                  <div className="absolute -top-6 left-1/2 -translate-x-1/2 whitespace-nowrap rounded bg-gray-800 px-1.5 py-0.5 text-xs text-white opacity-0 group-hover:opacity-100 pointer-events-none z-10">
                    MTBF: {asset.mtbf_hours.toFixed(1)}h
                  </div>
                </div>
                <div className="relative flex-1 group">
                  <div
                    className="w-full rounded-t bg-red-400"
                    style={{ height: `${mttrPct}%` }}
                  />
                  <div className="absolute -top-6 left-1/2 -translate-x-1/2 whitespace-nowrap rounded bg-gray-800 px-1.5 py-0.5 text-xs text-white opacity-0 group-hover:opacity-100 pointer-events-none z-10">
                    MTTR: {asset.mttr_hours.toFixed(1)}h
                  </div>
                </div>
              </div>
              {/* Label */}
              <div className="text-center">
                <p className="text-xs font-medium text-gray-700">{asset.asset_tag}</p>
                <p className="text-xs text-gray-400">
                  {(asset.availability * 100).toFixed(1)}% disp.
                </p>
              </div>
            </div>
          )
        })}
      </div>
      {/* Legend */}
      <div className="mt-2 flex justify-center gap-4 text-xs text-gray-600">
        <span className="flex items-center gap-1.5">
          <span className="inline-block h-3 w-3 rounded bg-blue-500" /> MTBF (h)
        </span>
        <span className="flex items-center gap-1.5">
          <span className="inline-block h-3 w-3 rounded bg-red-400" /> MTTR (h)
        </span>
      </div>
    </div>
  )
}
