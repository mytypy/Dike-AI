import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// В dev все запросы /api/* проксируются на бэкенд (см. VITE_PROXY),
// поэтому работаем как с одним origin — без проблем с CORS и cookie.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: process.env.VITE_PROXY || 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
  preview: { port: 4173, host: true },
})
