import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

const backend = 'http://127.0.0.1:8000';
const proxy = { '/api': backend, '/accounts': backend, '/admin': backend, '/static': backend };

export default defineConfig({
  plugins: [react()],
  preview: { proxy },
  server: {
    port: 5173,
    host: '127.0.0.1',
    proxy
  }
});
