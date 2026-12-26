
import { WifiOff } from 'lucide-react'

import {
  useOnlineStatus,
} from '../../hooks/useOnlineStatus'

export default function OfflineBanner() {
  const isOnline = useOnlineStatus()

  if (isOnline) return null

  return (
    <div
      role="status"
      className="border-b border-amber-500/30 bg-amber-500/10"
    >
      <div className="app-container flex items-center gap-3 py-3">

        <WifiOff
          size={20}
          className="shrink-0 text-amber-600"
        />

        <div>
          <p className="text-sm font-bold text-amber-600">
            You are offline
          </p>

          <p className="text-secondary text-xs">
            Showing saved match data. Live updates will
            resume when your connection returns.
          </p>
        </div>

      </div>
    </div>
  )
}
