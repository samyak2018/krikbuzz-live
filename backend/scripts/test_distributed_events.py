import asyncio
import json
import time

from uuid import uuid4

import httpx
import websockets

from app.core.redis_client import (
    initialize_redis,
    close_redis,
)

from app.services.event_service import publish_event


async def receive_test_event(ws, event_id):

    async with asyncio.timeout(15):

        while True:

            message = json.loads(await ws.recv())

            if (
                message.get("type") == "redis_test"
                and message.get("eventId") == event_id
            ):
                return message


async def main():

    async with httpx.AsyncClient(timeout=15) as http:

        for port in [8000, 8001]:

            response = await http.get(
                f"http://127.0.0.1:{port}/api/health"
            )

            response.raise_for_status()

            assert response.json()["status"] == "ok"

            print(f"Instance {port}: HEALTH PASSED")

        response = await http.get(
            "http://127.0.0.1:8000/api/matches/demo"
        )

        response.raise_for_status()

        sequence = response.json()["lastSeq"]

    client = await initialize_redis()

    if client is None:
        raise RuntimeError("Redis is disabled")

    try:

        async with (
            websockets.connect(
                f"ws://127.0.0.1:8000/ws"
                f"?matchId=demo&since={sequence}"
            ) as ws_a,

            websockets.connect(
                f"ws://127.0.0.1:8001/ws"
                f"?matchId=demo&since={sequence}"
            ) as ws_b,
        ):

            print("Both WebSocket connections established")

            # Allow both servers to register their clients.
            await asyncio.sleep(1)

            event_id = uuid4().hex

            message = {
                "type": "redis_test",
                "matchId": "demo",
                "eventId": event_id,
                "text": "Distributed event verification",
            }

            start = time.perf_counter()

            published = await publish_event(
                match_id="demo",
                message=message,
            )

            assert published, "Redis publication failed"

            result_a, result_b = await asyncio.gather(
                receive_test_event(ws_a, event_id),
                receive_test_event(ws_b, event_id),
            )

            assert result_a == message
            assert result_b == message

            elapsed = time.perf_counter() - start

            print("Instance A delivery: PASSED")
            print("Instance B delivery: PASSED")
            print("Event consistency: PASSED")
            print(f"Delivery time: {elapsed * 1000:.2f} ms")

            print("\nDISTRIBUTED EVENT TEST PASSED")

    finally:

        await close_redis()


if __name__ == "__main__":

    asyncio.run(
        main(),
        loop_factory=asyncio.SelectorEventLoop,
    )