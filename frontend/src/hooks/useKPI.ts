import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '@/services/api/client'

export interface AssetReliability {
  asset_id: string
  asset_tag: string
  asset_name: string
  failure_count: number
  mtbf_hours: number
  mttr_hours: number
  availability: number
}

export interface ReliabilityResponse {
  date_from: string
  date_to: string
  assets: AssetReliability[]
}

export interface DashboardSummary {
  period: string
  work_orders: {
    registered: number
    in_diagnosis: number
    in_execution: number
    completed_this_period: number
    overdue: number
  }
  availability_avg: number | null
  upcoming_maintenance_30d: number
  open_alerts: number
}

export interface AssetCostRow {
  asset_id: string
  asset_tag: string
  asset_name: string
  labor_cost: number
  spare_parts_cost: number
  total_cost: number
  work_order_count: number
}

export interface CostReport {
  date_from: string
  date_to: string
  total_cost: number
  assets: AssetCostRow[]
}

export interface AlertEvent {
  id: string
  alert_type: string
  entity_type: string
  entity_id: string
  plant_id: string
  message: string
  triggered_at: string
  acknowledged_at: string | null
  acknowledged_by: string | null
  email_sent: boolean
}

export function useReliability(plantId: string, dateFrom: string, dateTo: string, assetId?: string) {
  return useQuery({
    queryKey: ['reliability', plantId, dateFrom, dateTo, assetId],
    queryFn: async () => {
      const params = new URLSearchParams({ date_from: dateFrom, date_to: dateTo })
      if (assetId) params.set('asset_id', assetId)
      const res = await apiClient.get(`/plants/${plantId}/kpi/reliability?${params}`)
      return res.data as ReliabilityResponse
    },
    enabled: !!plantId && !!dateFrom && !!dateTo,
  })
}

export function useDashboard(plantId: string, period: 'week' | 'month' | 'quarter' = 'month') {
  return useQuery({
    queryKey: ['dashboard', plantId, period],
    queryFn: async () => {
      const res = await apiClient.get(`/plants/${plantId}/dashboard?period=${period}`)
      return res.data as DashboardSummary
    },
    enabled: !!plantId,
    staleTime: 60_000,
  })
}

export function useCostReport(plantId: string, dateFrom: string, dateTo: string, assetId?: string) {
  return useQuery({
    queryKey: ['cost-report', plantId, dateFrom, dateTo, assetId],
    queryFn: async () => {
      const params = new URLSearchParams({ date_from: dateFrom, date_to: dateTo })
      if (assetId) params.set('asset_id', assetId)
      const res = await apiClient.get(`/plants/${plantId}/reports/costs?${params}`)
      return res.data as CostReport
    },
    enabled: !!plantId && !!dateFrom && !!dateTo,
  })
}

export function useAlerts(plantId: string, acknowledged = false, alertType?: string) {
  return useQuery({
    queryKey: ['alerts', plantId, acknowledged, alertType],
    queryFn: async () => {
      const params = new URLSearchParams({ acknowledged: String(acknowledged) })
      if (alertType) params.set('type', alertType)
      const res = await apiClient.get(`/plants/${plantId}/alerts?${params}`)
      return res.data as AlertEvent[]
    },
    enabled: !!plantId,
  })
}

export function useAcknowledgeAlert() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (alertId: string) => {
      const res = await apiClient.post(`/alerts/${alertId}/acknowledge`)
      return res.data as AlertEvent
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['alerts'] }),
  })
}
