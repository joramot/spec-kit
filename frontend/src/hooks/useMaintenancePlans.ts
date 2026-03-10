import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '@/services/api/client'

export interface MaintenancePlan {
  id: string
  asset_id: string
  name: string
  trigger_type: 'time' | 'usage' | 'condition'
  trigger_interval_days: number | null
  trigger_interval_hours: number | null
  condition_description: string | null
  next_due_date: string | null
  active: boolean
}

export interface ScheduleEntry {
  id: string
  plan_id: string
  asset_id: string
  asset_name: string
  asset_tag: string
  title: string
  due_date: string | null
  status: 'planned' | 'generated' | 'completed'
  work_order_id: string | null
}

export function useMaintenancePlans(assetId: string | undefined) {
  return useQuery({
    queryKey: ['maintenance-plans', assetId],
    queryFn: async () => {
      const res = await apiClient.get(`/assets/${assetId}/maintenance-plans`)
      return res.data as MaintenancePlan[]
    },
    enabled: !!assetId,
  })
}

export function useMaintenanceSchedule(
  plantId: string,
  dateFrom: string,
  dateTo: string,
  assetId?: string,
) {
  return useQuery({
    queryKey: ['maintenance-schedule', plantId, dateFrom, dateTo, assetId],
    queryFn: async () => {
      const params = new URLSearchParams({ date_from: dateFrom, date_to: dateTo })
      if (assetId) params.set('asset_id', assetId)
      const res = await apiClient.get(`/plants/${plantId}/maintenance-schedule?${params}`)
      return res.data as ScheduleEntry[]
    },
    enabled: !!plantId && !!dateFrom && !!dateTo,
  })
}

export function useMutateMaintenancePlan(assetId: string) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (body: Record<string, unknown>) => {
      const res = await apiClient.post(`/assets/${assetId}/maintenance-plans`, body)
      return res.data as MaintenancePlan
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['maintenance-plans', assetId] }),
  })
}

export function useUpdateMaintenancePlan(planId: string, assetId: string) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (body: Record<string, unknown>) => {
      const res = await apiClient.patch(`/maintenance-plans/${planId}`, body)
      return res.data as MaintenancePlan
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['maintenance-plans', assetId] }),
  })
}

export function useGenerateFromPlan() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (planId: string) => {
      const res = await apiClient.post(`/maintenance-plans/${planId}/generate`)
      return res.data
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['work-orders'] }),
  })
}
