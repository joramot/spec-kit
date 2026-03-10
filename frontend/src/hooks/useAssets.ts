import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '../services/api/client'
import { useAuthStore } from '../store/authStore'

const plantId = () => useAuthStore.getState().user?.plant_id ?? ''

export const useAssetTree = (flat = false) =>
  useQuery({
    queryKey: ['assets', 'tree', flat],
    queryFn: () =>
      apiClient.get(`/plants/${plantId()}/assets`, { params: { flat } }).then(r => r.data),
    enabled: !!plantId(),
  })

export const useAsset = (assetId: string) =>
  useQuery({
    queryKey: ['assets', assetId],
    queryFn: () => apiClient.get(`/assets/${assetId}`).then(r => r.data),
    enabled: !!assetId,
  })

export const useAssetHistory = (assetId: string) =>
  useQuery({
    queryKey: ['assets', assetId, 'history'],
    queryFn: () => apiClient.get(`/assets/${assetId}/history`).then(r => r.data),
    enabled: !!assetId,
  })

export const useCreateAsset = () => {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (data: Record<string, unknown>) =>
      apiClient.post(`/plants/${plantId()}/assets`, data).then(r => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['assets'] }),
  })
}

export const useUpdateAsset = (assetId: string) => {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (data: Record<string, unknown>) =>
      apiClient.patch(`/assets/${assetId}`, data).then(r => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['assets'] }),
  })
}

export const useDeactivateAsset = (assetId: string) => {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (reason: string) =>
      apiClient.post(`/assets/${assetId}/deactivate`, { reason }).then(r => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['assets'] }),
  })
}

export const useAssetFamilies = () =>
  useQuery({
    queryKey: ['asset-families'],
    queryFn: () => apiClient.get('/asset-families').then(r => r.data),
  })

export const useDocuments = (assetId: string) =>
  useQuery({
    queryKey: ['assets', assetId, 'documents'],
    queryFn: () => apiClient.get(`/assets/${assetId}/documents`).then(r => r.data),
    enabled: !!assetId,
  })
