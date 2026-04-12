import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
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
      // ── Backend API ─────────────────────────────────────────────────────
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

      // ── Anthropic CORS workaround ────────────────────────────────────────
      // api.anthropic.com blocks direct browser requests (no CORS headers).
      // The frontend calls  /__proxy/anthropic/v1/messages  when
      // VITE_ANTHROPIC_USE_PROXY=1; this rule strips the prefix and forwards.
      '/__proxy/anthropic': {
        target: 'https://api.anthropic.com',
        changeOrigin: true,
        rewrite: (p) => p.replace(/^\/__proxy\/anthropic/, ''),
      },

      // ── Google Gemini CORS workaround (optional) ─────────────────────────
      '/__proxy/gemini': {
        target: 'https://generativelanguage.googleapis.com',
        changeOrigin: true,
        rewrite: (p) => p.replace(/^\/__proxy\/gemini/, ''),
      },

      // ── Ollama local (already same-origin in dev, proxy kept for clarity) ─
      // Ollama at 127.0.0.1:11434 is accessible directly from the browser, so
      // no proxy is strictly required — but having it avoids mixed-content
      // issues if the site is ever served over HTTPS.
      '/__proxy/ollama': {
        target: 'http://127.0.0.1:11434',
        changeOrigin: true,
        rewrite: (p) => p.replace(/^\/__proxy\/ollama/, ''),
      },
    },
  },
})
