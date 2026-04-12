/**
 * modelStore — global store to track available healthy AI models
 * and the currently active model selected by the user.
 *
 * Priority for model list:
 *  1. Live response from /api/providers/* (backend running)
 *  2. VITE_* env vars in .env (offline / no backend)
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

// ─── Build fallback model list from VITE_* env vars ──────────────────────────
// Called when the backend is unreachable so the UI still shows something useful.
// Use non-secret `VITE_*_ENABLED` flags — never reference API keys in client code
// (Vite inlines `import.meta.env.VITE_*` and would embed secrets in the bundle).
function envFlag(v: string | undefined): boolean {
  if (v === undefined || v === '') return false
  const s = v.toLowerCase()
  return s === '1' || s === 'true' || s === 'yes'
}

/** Map VITE_LLM_PROVIDER values to internal `provider_id` used in ModelOption. */
function preferredToProviderId(preferred: string): string {
  if (preferred === 'gemini') return 'google_gemini'
  if (preferred === 'openai') return 'openai_text'
  return preferred
}

function buildEnvFallbacks(): { image: ModelOption[]; text: ModelOption[] } {
  const image: ModelOption[] = []
  const text: ModelOption[] = []

  const provider = import.meta.env.VITE_LLM_PROVIDER || ''

  // Ollama — local daemon OR cloud (api.ollama.com) when VITE_OLLAMA_CLOUD is set
  const ollamaModel  = import.meta.env.VITE_OLLAMA_MODEL
  const ollamaUrl    = import.meta.env.VITE_OLLAMA_BASE_URL
  const ollamaIsCloud = envFlag(import.meta.env.VITE_OLLAMA_CLOUD)
  if (ollamaUrl || ollamaIsCloud || provider === 'ollama') {
    text.push({
      provider_id:  'ollama',
      display_name: ollamaIsCloud
        ? `Ollama Cloud — ${ollamaModel || 'gemma4:e2b'}`
        : `Ollama — ${ollamaModel || 'local'}`,
      is_local:     !ollamaIsCloud,
      type:         'text',
      capabilities: ['text_generation', 'text_streaming'],
    })
  }

  // Anthropic Claude (text)
  if (envFlag(import.meta.env.VITE_ANTHROPIC_ENABLED) || provider === 'anthropic') {
    const model = import.meta.env.VITE_ANTHROPIC_MODEL || 'claude-sonnet-4-5'
    text.push({
      provider_id:  'anthropic',
      display_name: `Claude — ${model}`,
      is_local:     false,
      type:         'text',
      capabilities: ['text_generation', 'text_streaming', 'vision'],
    })
  }

  // Google Gemini (text)
  if (envFlag(import.meta.env.VITE_GEMINI_ENABLED) || provider === 'gemini') {
    const model = import.meta.env.VITE_GEMINI_MODEL || 'gemini-2.5-flash'
    text.push({
      provider_id:  'google_gemini',
      display_name: `Gemini — ${model}`,
      is_local:     false,
      type:         'text',
      capabilities: ['text_generation', 'text_streaming', 'vision'],
    })
  }

  // OpenAI (image + text)
  if (envFlag(import.meta.env.VITE_OPENAI_ENABLED) || provider === 'openai') {
    const model = import.meta.env.VITE_OPENAI_MODEL || 'gpt-4o-mini'
    const imageModel: ModelOption = {
      provider_id:  'openai_dalle',
      display_name: `DALL·E (OpenAI)`,
      is_local:     false,
      type:         'image',
      capabilities: ['image_generation'],
    }
    const textModel: ModelOption = {
      provider_id:  'openai_text',
      display_name: `OpenAI — ${model}`,
      is_local:     false,
      type:         'text',
      capabilities: ['text_generation', 'text_streaming', 'vision'],
    }
    image.push(imageModel)
    text.push(textModel)
  }

  return { image, text }
}

// ─────────────────────────────────────────────────────────────────────────────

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
        if (
          get().lastFetched &&
          now - get().lastFetched! < 60_000 &&
          (get().imageModels.length > 0 || get().textModels.length > 0)
        ) return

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
            // Keep selection if the model is still online, else pick first available
            selectedImageModel:
              imageModels.find((m) => m.provider_id === currentImg?.provider_id) ??
              imageModels[0] ??
              null,
            selectedTextModel:
              textModels.find((m) => m.provider_id === currentTxt?.provider_id) ??
              textModels[0] ??
              null,
          })
        } catch {
          // Backend unavailable — populate from VITE_* env vars so the UI
          // still shows the configured providers.
          const fallback = buildEnvFallbacks()

          // Determine which text model to pre-select based on VITE_LLM_PROVIDER
          const preferred = import.meta.env.VITE_LLM_PROVIDER || ''
          const preferredId = preferredToProviderId(preferred)
          const currentTxt = get().selectedTextModel
          const autoText =
            fallback.text.find((m) => m.provider_id === currentTxt?.provider_id) ??
            fallback.text.find((m) => m.provider_id === preferredId) ??
            fallback.text.find((m) => m.provider_id === 'ollama') ??
            fallback.text[0] ??
            null

          const currentImg = get().selectedImageModel
          const autoImage =
            fallback.image.find((m) => m.provider_id === currentImg?.provider_id) ??
            fallback.image[0] ??
            null

          set({
            imageModels: fallback.image,
            textModels:  fallback.text,
            loading: false,
            lastFetched: now,
            selectedImageModel: autoImage,
            selectedTextModel:  autoText,
          })
        }
      },

      setSelectedImageModel: (model) => set({ selectedImageModel: model }),
      setSelectedTextModel:  (model) => set({ selectedTextModel: model }),
    }),
    {
      name: 'creative-os-model-selection',
      partialize: (state) => ({
        selectedImageModel: state.selectedImageModel,
        selectedTextModel:  state.selectedTextModel,
      }),
    }
  )
)
