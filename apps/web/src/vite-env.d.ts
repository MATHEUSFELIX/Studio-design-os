/// <reference types="vite/client" />

interface ImportMetaEnv {
  // ── Active provider ──────────────────────────────────────────────────────
  readonly VITE_LLM_PROVIDER: string

  // ── OpenAI ───────────────────────────────────────────────────────────────
  /** Set to 1/true when backend has OPENAI configured (never put API keys in VITE_*). */
  readonly VITE_OPENAI_ENABLED: string
  readonly VITE_OPENAI_BASE_URL: string
  readonly VITE_OPENAI_MODEL: string

  // ── Google Gemini ─────────────────────────────────────────────────────────
  readonly VITE_GEMINI_ENABLED: string
  readonly VITE_GEMINI_MODEL: string

  // ── Anthropic Claude ──────────────────────────────────────────────────────
  readonly VITE_ANTHROPIC_ENABLED: string
  readonly VITE_ANTHROPIC_MODEL: string
  readonly VITE_ANTHROPIC_USE_PROXY: string

  // ── Ollama (local daemon or cloud via api.ollama.com) ────────────────────
  /** Set to 1/true for Ollama Cloud (backend uses OLLAMA_API_KEY; never in VITE_*). */
  readonly VITE_OLLAMA_CLOUD: string
  readonly VITE_OLLAMA_BASE_URL: string
  readonly VITE_OLLAMA_MODEL: string

  // ── Optional data API ────────────────────────────────────────────────────
  readonly VITE_DATA_API_BASE_URL: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
