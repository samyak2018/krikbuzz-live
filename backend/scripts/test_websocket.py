
import asyncio
import json
import time

import websockets


BASE_URL = "ws://127.0.0.1:8000/ws"
MATCH_ID = "demo"
TOTAL_MESSAGES = 10


async def main():

    last_seq = 0

    uri = (
        f"{BASE_URL}"
        f"?matchId={MATCH_ID}&since={last_seq}"
    )

    print("Connecting to Krikbuzz Live...")

    async with websockets.connect(uri) as websocket:

        print("WebSocket connected successfully")
        print("-" * 65)

        received = 0
        previous_time = None

        while received < TOTAL_MESSAGES:

            raw_message = await asyncio.wait_for(
                websocket.recv(),
                timeout=30,
            )

            ball = json.loads(raw_message)

            if ball.get("type") != "ball":
                continue

            seq = ball["seq"]

            assert seq == last_seq + 1, (
                f"Sequence error: "
                f"Expected {last_seq + 1}, got {seq}"
            )

            now = time.monotonic()

            interval = (
                now - previous_time
                if previous_time is not None
                else 0
            )

            print(
                f"SEQ: {seq} | "
                f"Score: {ball['totalRuns']}/"
                f"{ball['wickets']} | "
                f"Overs: {ball['overs']} | "
                f"Interval: {interval:.3f}s"
            )

            last_seq = seq
            previous_time = now
            received += 1

        print("-" * 65)
        print("TEST PASSED")
        print(f"Messages received: {received}")
        print(f"Last sequence: {last_seq}")
        print("No duplicate or missing sequences")


if __name__ == "__main__":
    asyncio.run(main())
