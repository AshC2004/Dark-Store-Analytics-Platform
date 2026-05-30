import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api/v1': { target: 'http://localhost:8000', changeOrigin: true },
      '/chat': {
        target: 'http://localhost:8020',
        changeOrigin: true,
        rewrite: (p) => p.replace(/^\/chat/, '/api/v1/chat'),
      },
      '/health': { target: 'http://localhost:8000', changeOrigin: true },
    },
  },
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: './src/test-setup.ts',
    coverage: {
      provider: 'v8',
      reporter: ['text', 'lcov'],
      thresholds: { lines: 80 },
    },
  },
})
