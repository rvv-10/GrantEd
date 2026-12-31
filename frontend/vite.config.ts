import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  plugins: [react()],
  // The packages we ship ask that their licences go with them.
  build: { license: { fileName: 'licences.md' } },
  server: {
    // The site and the API share one address, here and in production (Caddy). So the browser never
    // makes a cross-site request, and the API needs no CORS settings.
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
  test: {
    environment: 'jsdom',
    include: ['src/**/*.test.{ts,tsx}'],
    restoreMocks: true,
    unstubGlobals: true,
  },
})
