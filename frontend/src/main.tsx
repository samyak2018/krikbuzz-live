
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'

import { QueryClient } from '@tanstack/react-query'

import {
  PersistQueryClientProvider,
} from '@tanstack/react-query-persist-client'

import {
  createSyncStoragePersister,
} from '@tanstack/query-sync-storage-persister'

import './index.css'
import App from './App.tsx'

const CACHE_MAX_AGE = 7 * 24 * 60 * 60 * 1000

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5000,
      gcTime: CACHE_MAX_AGE,
      retry: 1,
      refetchOnWindowFocus: false,
      refetchOnReconnect: true,
      networkMode: 'online',
    },
  },
})

const persister = createSyncStoragePersister({
  storage: window.localStorage,
  key: 'krikbuzz-public-cache-v1',
  throttleTime: 1000,
})

const publicQueryKeys = new Set([
  'matches',
  'match',
  'scorecard',
])

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <PersistQueryClientProvider
      client={queryClient}
      persistOptions={{
        persister,
        maxAge: CACHE_MAX_AGE,
        buster: 'krikbuzz-v1',

        dehydrateOptions: {
          shouldDehydrateQuery: (query) =>
            query.state.status === 'success' &&
            publicQueryKeys.has(
              String(query.queryKey[0])
            ),

          shouldDehydrateMutation: () => false,
        },
      }}
    >
      <App />
    </PersistQueryClientProvider>
  </StrictMode>,
)
