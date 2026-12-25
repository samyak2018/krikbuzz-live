import asyncio
import logging

from dataclasses import dataclass, field
from typing import Any

from fastapi import WebSocket

from app.services.event_service import publish_event


logger = logging.getLogger("uvicorn.error")

MAX_QUEUE_SIZE = 1024


@dataclass(eq=False)
class ClientConnection:

    websocket: WebSocket
    match_id: str

    queue: asyncio.Queue = field(
        default_factory=lambda: asyncio.Queue(
            maxsize=MAX_QUEUE_SIZE
        )
    )

    overflowed: asyncio.Event = field(
        default_factory=asyncio.Event
    )


class ConnectionManager:

    def __init__(self):

        self.connections: dict[
            str, set[ClientConnection]
        ] = {}

        self.lock = asyncio.Lock()

    # =================================================
    # CONNECT
    # =================================================

    async def connect(
        self,
        websocket: WebSocket,
        match_id: str,
    ) -> ClientConnection:

        await websocket.accept()

        client = ClientConnection(
            websocket=websocket,
            match_id=match_id,
        )

        async with self.lock:

            self.connections.setdefault(
                match_id, set()
            ).add(client)

        logger.info(
            "WebSocket connected | Match: %s",
            match_id,
        )

        return client

    # =================================================
    # DISCONNECT
    # =================================================

    async def disconnect(
        self,
        client: ClientConnection,
    ):

        async with self.lock:

            clients = self.connections.get(
                client.match_id
            )

            if clients is not None:

                clients.discard(client)

                if not clients:

                    self.connections.pop(
                        client.match_id,
                        None,
                    )

        logger.info(
            "WebSocket disconnected | Match: %s",
            client.match_id,
        )

    # =================================================
    # LOCAL BROADCAST
    # =================================================

    async def broadcast_local(
        self,
        match_id: str,
        message: dict[str, Any],
    ) -> int:

        delivered = 0

        async with self.lock:

            clients = tuple(
                self.connections.get(
                    match_id, set()
                )
            )

            for client in clients:

                if client.overflowed.is_set():
                    continue

                try:

                    client.queue.put_nowait(
                        message.copy()
                    )

                    delivered += 1

                except asyncio.QueueFull:

                    client.overflowed.set()

                    logger.warning(
                        "Client queue full | Match: %s",
                        match_id,
                    )

        return delivered

    # =================================================
    # DISTRIBUTED BROADCAST
    # =================================================

    async def broadcast(
        self,
        match_id: str,
        message: dict[str, Any],
    ) -> int:

        # Deliver immediately to local clients.

        delivered = await self.broadcast_local(
            match_id=match_id,
            message=message,
        )

        # Forward to other backend instances.

        await publish_event(
            match_id=match_id,
            message=message,
        )

        return delivered

    # =================================================
    # CONNECTION COUNT
    # =================================================

    async def connection_count(
        self,
        match_id: str | None = None,
    ) -> int:

        async with self.lock:

            if match_id is not None:

                return len(
                    self.connections.get(
                        match_id, set()
                    )
                )

            return sum(
                len(clients)
                for clients in self.connections.values()
            )


manager = ConnectionManager()