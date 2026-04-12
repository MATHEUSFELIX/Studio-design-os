/**
 * modelStore — global store to track available healthy AI models
 * and the currently active model selected by the user.
 */
import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import api from '@/services/api'

export interface ModelOption {
  provider_id: string
  display_name: string
  is_local: boolean
  type: 'image' | 'text'
  capabilities: string[]
}

interface ModelStore {
  imageModels: ModelOption[]
  textModels: ModelOption[]
  selectedImageModel: ModelOption | null
  selectedTextModel: ModelOption | null
  loading: boolean
  lastFetched: number | null

  fetchModels: () => Promise<void>
  setSelectedImageModel: (model: ModelOption | null) => void
  setSelectedTextModel: (model: ModelOption | null) => void
}

export const useModelStore = create<ModelStore>()(
  persist(
    (set, get) => ({
      imageModels: [],
      textModels: [],
      selectedImageModel: null,
      selectedTextModel: null,
      loading: false,
      lastFetched: null,

      fetchModels: async () => {
        // Avoid refetching within 60 seconds
        const now = Date.now()
        if (get().lastFetched && now - get().lastFetched! < 60_000 && get().imageModels.length > 0) return

        set({ loading: true })
        try {
          const [imgRes, txtRes] = await Promise.all([
            api.get('/api/providers/image'),
            api.get('/api/providers/text'),
          ])

          const imageModels: ModelOption[] = (imgRes.data || [])
            .filter((p: any) => p.is_healthy)
            .map((p: any) => ({ ...p, type: 'image' }))

          const textModels: ModelOption[] = (txtRes.data || [])
            .filter((p: any) => p.is_healthy)
            .map((p: any) => ({ ...p, type: 'text' }))

          const currentImg = get().selectedImageModel
          const currentTxt = get().selectedTextModel

          set({
            imageModels,
            textModels,
            loading: false,
            lastFetched: now,
            // Keep selection if model is still online, otherwise auto-select first available
            selectedImageModel: imageModels.find(m => m.provider_id === currentImg?.provider_id) ?? imageModels[0] ?? null,
            selectedTextModel: textModels.find(m => m.provider_id === currentTxt?.provider_id) ?? textModels[0] ?? null,
          })
        } catch {
          set({ loading: false })
        }
      },

      setSelectedImageModel: (model) => set({ selectedImageModel: model }),
      setSelectedTextModel: (model) => set({ selectedTextModel: model }),
    }),
    {
      name: 'creative-os-model-selection',
      partialize: (state) => ({
        selectedImageModel: state.selectedImageModel,
        selectedTextModel: state.selectedTextModel,
      }),
    }
  )
)
