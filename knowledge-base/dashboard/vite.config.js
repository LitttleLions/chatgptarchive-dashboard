import { defineConfig } from 'vite'

export default defineConfig({
  base: './', // Use relative paths for assets
  build: {
    outDir: 'dist',
    emptyOutDir: true,
  },
  server: {
    host: '127.0.0.1', // Fix potential IPv6 delay
    fs: {
      allow: ['..']
    },
    watch: {
      // Ignore large content folders to prevent watcher overload
      ignored: ['**/public/content/**', '**/knowledge-base/**']
    }
  }
})
