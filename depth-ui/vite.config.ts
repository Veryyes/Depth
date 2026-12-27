/// <reference types="vitest/config" />
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [react()],
  build: {
    // Flask serves this folder (backend/configuration.py: STATIC_RESOURCES).
    outDir: 'build'
  },
  server: {
    port: 3000,
    // Proxy API calls to the Flask backend during development.
    proxy: {
      '/api': 'http://localhost:5000'
    }
  },
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: './src/setupTests.ts'
  }
});
