import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '@/services/api/client'
import { useAuthStore } from '@/store/authStore'

export interface WorkOrderSummary {
  id: string
  number: string
  asset: { id: string; tag: string; name: string } | null
  work_order_type: string
  status: string
  priority: number | null
  title: string
  reported_at: string
  reported_by: string | null
}

export interface WorkOrderDetail extends WorkOrderSummary {
  impact: number | null
  probability: number | null
  description: string
  diagnosis: string | null
  result_notes: string | null
  started_at: string | null
  completed_at: string | null
  closed_at: string | null
  maintenance_plan_id: string | null
  steps: { id: string; sequence: number; description: string; completed: boolean; completed_at: string | null }[]
  failure_modes: { id: string; description: string; root_cause: string | null; recorded_at: string }[]
  labor_entries: { id: string; user_id: string; hours: number; hourly_rate: number; date: string }[]
  spare_part_usages: { id: string; repuesto_id: string; quantity: number; unit_cost_at_use: number }[]
}

export function useWorkOrders(plantId: string, params?: Record<string, string | number | undefined>) {
  return useQuery({
    queryKey: ['work-orders', plantId, params],
    queryFn: async () => {
      const search = new URLSearchParams()
      if (params) {
        Object.entries(params).forEach(([k, v]) => {
          if (v !== undefined) search.set(k, String(v))
        })
      }
      const res = await apiClient.get(`/plants/${plantId}/work-orders?${search}`)
      return res.data as { items: WorkOrderSummary[]; total: number; page: number; page_size: number }
    },
    enabled: !!plantId,
  })
}

export function useWorkOrder(woId: string | undefined) {
  return useQuery({
    queryKey: ['work-order', woId],
    queryFn: async () => {
      const res = await apiClient.get(`/work-orders/${woId}`)
      return res.data as WorkOrderDetail
    },
    enabled: !!woId,
  })
}

export function useCreateWO(plantId: string) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (body: Record<string, unknown>) => {
      const res = await apiClient.post(`/plants/${plantId}/work-orders`, body)
      return res.data as WorkOrderSummary
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['work-orders', plantId] }),
  })
}

export function useTransitionWO() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async ({ woId, targetStatus, notes }: { woId: string; targetStatus: string; notes?: string }) => {
      const res = await apiClient.patch(`/work-orders/${woId}/transition`, { target_status: targetStatus, notes })
      return res.data as WorkOrderSummary
    },
    onSuccess: (data) => {
      qc.invalidateQueries({ queryKey: ['work-order', data.id] })
      qc.invalidateQueries({ queryKey: ['work-orders'] })
    },
  })
}

export function useAddLaborEntry(woId: string) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (body: { hours: number; hourly_rate: number; date: string }) => {
      const res = await apiClient.post(`/work-orders/${woId}/labor`, body)
      return res.data
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['work-order', woId] }),
  })
}

export function useConsumeSpare(woId: string) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (body: { repuesto_id: string; quantity: number }) => {
      const res = await apiClient.post(`/work-orders/${woId}/spare-parts`, body)
      return res.data
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['work-order', woId] }),
  })
}

export function useAddFailureMode(woId: string) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (body: { description: string; root_cause?: string }) => {
      const res = await apiClient.post(`/work-orders/${woId}/failure-modes`, body)
      return res.data
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['work-order', woId] }),
  })
}
