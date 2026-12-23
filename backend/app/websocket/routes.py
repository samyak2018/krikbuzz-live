
import asyncio
import logging

from fastapi import APIRouter, WebSocket
from starlette.websockets import WebSocketDisconnect

from app.db.session import AsyncSessionLocal

from app.services.match_service import (
    match_exists,
    get_match_balls,
)

from app.websocket.manager import manager


router = APIRouter()

logger = logging.getLogger("uvicorn.error")

SEND_TIMEOUT = 5.0


async def send_message(websocket, payload):

    await asyncio.wait_for(
        websocket.send_json(payload),
        timeout=SEND_TIMEOUT,
    )


async def send_deliveries(
    client,
    last_seq,
):

    while True:

        payload = await client.queue.get()

        if client.overflowed.is_set():
            return

        seq = payload.get("seq")

        # Ignore deliveries already sent during replay.
        if seq is not None:

            if seq <= last_seq:
                continue

            # Close on sequence gaps so the client
            # can reconnect and recover missed balls.
            if seq != last_seq + 1:
                return

        await send_message(
            client.websocket,
            payload,
        )

        if seq is not None:
            last_seq = seq


async def receive_messages(websocket):

    while True:

        message = await websocket.receive()

        if message["type"] == "websocket.disconnect":
            return


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    match_id = websocket.query_params.get(
        "matchId", "demo"
    )

    try:

        since = int(
            websocket.query_params.get("since", "0")
        )

        if since < 0:
            raise ValueError

    except ValueError:

        await websocket.close(code=1008)
        return

    client = None
    tasks = []

    try:

        # Validate match before accepting connection.
        async with AsyncSessionLocal() as db:

            exists = await match_exists(
                db, match_id
            )

        if not exists:

            await websocket.close(code=1008)
            return

        # Subscribe before querying history.
        # New deliveries are buffered during replay.
        client = await manager.connect(
            websocket,
            match_id,
        )

        last_seq = since

        # Replay historical deliveries.
        async with AsyncSessionLocal() as db:

            history = await get_match_balls(
                db=db,
                match_id=match_id,
                since=since,
            )

        for ball in history:

            if client.overflowed.is_set():
                return

            if ball.seq <= last_seq:
                continue

            if ball.seq != last_seq + 1:
                return

            await send_message(
                websocket,
                ball.model_dump(mode="json"),
            )

            last_seq = ball.seq

        logger.info(
            "Replay completed | Match: %s | Seq: %s",
            match_id,
            last_seq,
        )

        # Start live sender and disconnect monitor.
        tasks = [
            asyncio.create_task(
                send_deliveries(client, last_seq)
            ),
            asyncio.create_task(
                receive_messages(websocket)
            ),
            asyncio.create_task(
                client.overflowed.wait()
            ),
        ]

        done, pending = await asyncio.wait(
            tasks,
            return_when=asyncio.FIRST_COMPLETED,
        )

        for task in done:
            task.result()

    except WebSocketDisconnect:
        pass

    except asyncio.CancelledError:
        raise

    except Exception:

        logger.exception(
            "WebSocket error | Match: %s",
            match_id,
        )

    finally:

        for task in tasks:
            task.cancel()

        if tasks:

            await asyncio.gather(
                *tasks,
                return_exceptions=True,
            )

        if client is not None:

            await manager.disconnect(client)

            try:
                await websocket.close(code=1012)

            except (RuntimeError, WebSocketDisconnect):
                pass
