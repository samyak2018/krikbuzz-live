
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),

    VitePWA({
      registerType: 'autoUpdate',

      includeAssets: [
        'favicon.svg',
        'pwa-192.png',
        'pwa-512.png',
        'push-handler.js',
      ],

      manifest: {
        id: '/',
        name: 'Krikbuzz Live - Cricket Match Centre',
        short_name: 'Krikbuzz Live',

        description:
          'Real-time cricket scores, AI commentary, predictions and match insights.',

        theme_color: '#087F5B',
        background_color: '#F3F4F6',

        display: 'standalone',
        orientation: 'any',

        start_url: '/',
        scope: '/',

        categories: ['sports', 'entertainment'],

        icons: [
          {
            src: 'pwa-192.png',
            sizes: '192x192',
            type: 'image/png',
            purpose: 'any',
          },
          {
            src: 'pwa-512.png',
            sizes: '512x512',
            type: 'image/png',
            purpose: 'any maskable',
          },
        ],
      },

      workbox: {
        importScripts: ['push-handler.js'],

        globPatterns: [
          '**/*.{js,css,html,ico,png,svg,woff,woff2}',
        ],

        cleanupOutdatedCaches: true,
        clientsClaim: true,
        skipWaiting: true,

        navigateFallback: '/index.html',

        navigateFallbackDenylist: [
          /^\/api\//,
          /^\/ws/,
        ],
      },

      devOptions: {
        enabled: false,
      },
    }),
  ],

  server: {
    host: 'localhost',
    port: 5173,
    strictPort: true,
  },
})
