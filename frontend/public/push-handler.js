
self.addEventListener('push', (event) => {
  let payload = {}

  try {
    payload = event.data ? event.data.json() : {}
  } catch {
    payload = {}
  }

  event.waitUntil(
    self.registration.showNotification(
      payload.title || 'Krikbuzz Live',
      {
        body: payload.body || 'New cricket match update',
        icon: '/pwa-192.png',
        badge: '/pwa-192.png',
        tag: payload.tag || 'krikbuzz-update',
        data: {
          url: '/#live',
        },
        vibrate: [150, 80, 150],
      }
    )
  )
})

self.addEventListener('notificationclick', (event) => {
  event.notification.close()

  event.waitUntil(
    (async () => {
      const windows = await self.clients.matchAll({
        type: 'window',
        includeUncontrolled: true,
      })

      for (const client of windows) {
        if (
          new URL(client.url).origin === self.location.origin
        ) {
          await client.navigate('/#live')
          return client.focus()
        }
      }

      return self.clients.openWindow('/#live')
    })()
  )
})
