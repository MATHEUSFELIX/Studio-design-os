import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig(({ mode }) => {
  // Load ALL env vars (not just VITE_*) so we can use them in this config file.
  const env = loadEnv(mode, process.cwd(), '')

  // Ollama target: use the configured URL (cloud or local)
  const ollamaTarget = env.VITE_OLLAMA_BASE_URL || 'http://127.0.0.1:11434'

  return {
    plugins: [react()],
    resolve: {
      alias: {
        '@': path.resolve(__dirname, './src'),
      },
    },
    server: {
      port: 3000,
      strictPort: true,
      proxy: {
        // ── Backend API ───────────────────────────────────────────────────
        '/api': {
          target: 'http://localhost:8000',
          changeOrigin: true,
        },
        '/auth': {
          target: 'http://localhost:8000',
          changeOrigin: true,
        },
        '/uploads': {
          target: 'http://localhost:8000',
          changeOrigin: true,
        },

        // ── Anthropic CORS workaround ────────────────────────────────────
        // api.anthropic.com blocks direct browser requests (no CORS headers).
        // Frontend calls /__proxy/anthropic/v1/messages when VITE_ANTHROPIC_USE_PROXY=1.
        '/__proxy/anthropic': {
          target: 'https://api.anthropic.com',
          changeOrigin: true,
          rewrite: (p) => p.replace(/^\/__proxy\/anthropic/, ''),
        },

        // ── Google Gemini CORS workaround ────────────────────────────────
        '/__proxy/gemini': {
          target: 'https://generativelanguage.googleapis.com',
          changeOrigin: true,
          rewrite: (p) => p.replace(/^\/__proxy\/gemini/, ''),
        },

        // ── Ollama (local or cloud) ───────────────────────────────────────
        // Target is driven by VITE_OLLAMA_BASE_URL in .env:
        //   local  → http://127.0.0.1:11434   (default)
        //   cloud  → https://api.ollama.com   (when VITE_OLLAMA_CLOUD / backend key)
        '/__proxy/ollama': {
          target: ollamaTarget,
          changeOrigin: true,
          rewrite: (p) => p.replace(/^\/__proxy\/ollama/, ''),
        },
      },
    },
  }
})
