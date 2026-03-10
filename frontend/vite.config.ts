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
    port: 5173,
    proxy: {
      '/auth': 'http://localhost:8000',
      '/syllabus': 'http://localhost:8000',
      '/plans': 'http://localhost:8000',
      '/teach': 'http://localhost:8000',
      '/quiz': 'http://localhost:8000',
      '/current-affairs': 'http://localhost:8000',
      '/answers': 'http://localhost:8000',
      '/revision': 'http://localhost:8000',
      '/analytics': 'http://localhost:8000',
      '/health': 'http://localhost:8000',
    },
  },
})
