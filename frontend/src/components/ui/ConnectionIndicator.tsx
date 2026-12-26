import { Wifi, WifiOff } from 'lucide-react'

import type {
  ConnectionStatus,
} from '../../types/cricket'

export default function ConnectionIndicator({
  status,
}: {
  status: ConnectionStatus
}) {
  const connected = status === 'connected'

  return (
    <div
      role="status"
      className={`flex items-center gap-2 text-xs font-semibold ${
        connected
          ? 'text-[var(--success)]'
          : 'text-[var(--warning)]'
      }`}
    >
      {connected ? (
        <Wifi size={15} />
      ) : (
        <WifiOff size={15} />
      )}

      {connected
        ? 'Live connected'
        : status === 'connecting'
          ? 'Connecting...'
          : status === 'reconnecting'
            ? 'Reconnecting...'
            : 'Disconnected'}
    </div>
  )
}