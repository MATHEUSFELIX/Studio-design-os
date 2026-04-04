import { create } from 'zustand'
import api from '@/services/api'
import type { Design, JobStatus } from '@/types/design'

interface DesignState {
  designs: Design[]
  currentDesign: Design | null
  loading: boolean
  total: number

  fetchDesigns: (params?: Record<string, string>) => Promise<void>
  fetchDesign: (id: string) => Promise<void>
  uploadSketch: (file: File, brandId: string, notes: string, attributes?: string) => Promise<Design>
  pollJob: (jobId: string) => Promise<JobStatus>
}

export const useDesignStore = create<DesignState>((set) => ({
  designs: [],
  currentDesign: null,
  loading: false,
  total: 0,

  fetchDesigns: async (params) => {
    set({ loading: true })
    try {
      const res = await api.get('/api/v1/designs', { params })
      const data = res.data.data
      set({ designs: data.designs, total: data.total })
    } finally {
      set({ loading: false })
    }
  },

  fetchDesign: async (id) => {
    set({ loading: true })
    try {
      const res = await api.get(`/api/v1/designs/${id}`)
      set({ currentDesign: res.data.data })
    } finally {
      set({ loading: false })
    }
  },

  uploadSketch: async (file, brandId, notes, attributes) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('brand_id', brandId)
    formData.append('user_notes', notes)
    if (attributes) formData.append('attributes', attributes)
    const res = await api.post('/api/v1/designs/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return res.data.data
  },

  pollJob: async (jobId) => {
    const res = await api.get(`/api/v1/jobs/${jobId}`)
    return res.data.data
  },
}))
