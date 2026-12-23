
import asyncio
import json
import time

from urllib.request import urlopen

import websockets


HTTP_URL = "http://127.0.0.1:8000"
WS_URL = "ws://127.0.0.1:8000/ws"

MATCH_ID = "demo"

TOTAL_CLIENTS = 50
TOTAL_MESSAGES = 10


def get_latest_sequence():

    with urlopen(
        f"{HTTP_URL}/api/matches/{MATCH_ID}",
        timeout=30,
    ) as response:

        return json.load(response)["lastSeq"]


async def run_client(
    client_id,
    since,
    ready_queue,
    start_event,
):

    uri = (
        f"{WS_URL}"
        f"?matchId={MATCH_ID}&since={since}"
    )

    last_seq = since
    received = {}

    async with websockets.connect(
        uri,
        open_timeout=60,
    ) as websocket:

        await ready_queue.put(client_id)

        await start_event.wait()

        for _ in range(TOTAL_MESSAGES):

            raw = await asyncio.wait_for(
                websocket.recv(),
                timeout=60,
            )

            received_at = time.perf_counter()

            ball = json.loads(raw)

            assert ball["type"] == "ball"

            seq = ball["seq"]

            assert seq == last_seq + 1, (
                f"Client {client_id}: "
                f"Expected {last_seq + 1}, got {seq}"
            )

            received[seq] = received_at
            last_seq = seq

    print(
        f"Client {client_id:02d} | PASSED | "
        f"Received: {len(received)} | "
        f"Last SEQ: {last_seq}"
    )

    return received


async def main():

    since = await asyncio.to_thread(
        get_latest_sequence
    )

    print("=" * 65)
    print("KRIKBUZZ LIVE - WEBSOCKET LOAD TEST")
    print("=" * 65)

    print(f"Total clients: {TOTAL_CLIENTS}")
    print(f"Messages per client: {TOTAL_MESSAGES}")
    print(f"Starting sequence: {since}")

    ready_queue = asyncio.Queue()
    start_event = asyncio.Event()

    started_at = time.perf_counter()

    tasks = [
        asyncio.create_task(
            run_client(
                client_id,
                since,
                ready_queue,
                start_event,
            )
        )
        for client_id in range(
            1, TOTAL_CLIENTS + 1
        )
    ]

    try:

        for _ in range(TOTAL_CLIENTS):

            await asyncio.wait_for(
                ready_queue.get(),
                timeout=60,
            )

        print("\nAll 50 clients connected.")
        print("Starting message reception...\n")

        start_event.set()

        results = await asyncio.gather(
            *tasks,
            return_exceptions=True,
        )

    finally:

        for task in tasks:
            if not task.done():
                task.cancel()

        await asyncio.gather(
            *tasks,
            return_exceptions=True,
        )

    successful = [
        result
        for result in results
        if isinstance(result, dict)
    ]

    failed = [
        result
        for result in results
        if isinstance(result, BaseException)
    ]

    total_received = sum(
        len(result)
        for result in successful
    )

    expected_messages = (
        TOTAL_CLIENTS * TOTAL_MESSAGES
    )

    elapsed = time.perf_counter() - started_at

    print("\n" + "=" * 65)
    print("LOAD TEST RESULTS")
    print("=" * 65)

    print(f"Total clients: {TOTAL_CLIENTS}")
    print(f"Successful clients: {len(successful)}")
    print(f"Failed clients: {len(failed)}")

    print(f"Expected messages: {expected_messages}")
    print(f"Received messages: {total_received}")

    print(
        f"Success rate: "
        f"{len(successful) / TOTAL_CLIENTS * 100:.2f}%"
    )

    print(f"Total duration: {elapsed:.3f}s")

    if failed:

        print("\nERROR DETAILS:")

        for error in failed:
            print(repr(error))

    if (
        len(successful) == TOTAL_CLIENTS
        and total_received == expected_messages
    ):

        print("\nALL 50 CLIENTS PASSED")
        print("No duplicate or missing sequences")

    else:

        raise RuntimeError("LOAD TEST FAILED")


if __name__ == "__main__":
    asyncio.run(main())
