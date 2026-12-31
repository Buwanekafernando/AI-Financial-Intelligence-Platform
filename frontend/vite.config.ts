import { fileURLToPath } from 'node:url'
import { readFileSync } from 'node:fs'
import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
import tailwind from '@tailwindcss/vite'

const brand = fileURLToPath(new URL('../assets/brand', import.meta.url))
export default defineConfig({
  plugins: [react(), tailwind(), {
    name: 'fintrix-favicon',
    transformIndexHtml() {
      const svg = readFileSync(brand + '/fintrix-icon.svg', 'base64')
      return [{ tag: 'link', attrs: { rel: 'icon', href: 'data:image/svg+xml;base64,' + svg } }]
    },
  }],
  resolve: { alias: { '@brand': brand } },
  server: {
    fs: { allow: ['.', brand] },
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
  test: { environment: 'jsdom' },
})
