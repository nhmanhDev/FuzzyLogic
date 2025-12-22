import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { resolve } from 'path'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 8000,
    allowedHosts: ['nhmanhai4e.click'],
    proxy: {
      '/api': {
        target: 'http://localhost:3000', // ⚠️ sửa luôn chỗ này
        changeOrigin: true
      }
    }
  },
  resolve: {
    alias: {
      '@': resolve(__dirname, './src')
    }
  },
  publicDir: 'public'
})
