
import asyncio
import json
import time
import statistics

from urllib.request import urlopen

import websockets


TOTAL_CLIENTS = 50
MESSAGES_PER_CLIENT = 10

HTTP_URL = "http://127.0.0.1:8000"
WS_URL = "ws://127.0.0.1:8000/ws"


def get_latest_sequence():

    with urlopen(
        f"{HTTP_URL}/api/matches/demo",
        timeout=30,
    ) as response:

        return json.load(response)["lastSeq"]


async def run_client(since, ready, start):

    latencies = []
    last_seq = since

    uri = f"{WS_URL}?matchId=demo&since={since}"

    async with websockets.connect(
        uri,
        open_timeout=60,
    ) as websocket:

        await ready.put(True)
        await start.wait()

        while len(latencies) < MESSAGES_PER_CLIENT:

            raw = await asyncio.wait_for(
                websocket.recv(),
                timeout=60,
            )

            received_at = time.time()
            ball = json.loads(raw)

            if ball.get("type") != "ball":
                continue

            seq = ball["seq"]

            assert seq == last_seq + 1, (
                f"Sequence gap: {last_seq} -> {seq}"
            )

            last_seq = seq

            published_at = ball.get("publishedAt")

            # Historical replay has no publication timestamp.
            if published_at is None:
                continue

            # Ignore deliveries published before all
            # clients completed their connection handshake.
            if published_at < start_time:
                continue

            latency = (
                received_at - published_at
            ) * 1000

            latencies.append(latency)

    return latencies


start_time = 0.0


async def main():

    global start_time

    since = await asyncio.to_thread(
        get_latest_sequence
    )

    ready = asyncio.Queue()
    start = asyncio.Event()

    tasks = [
        asyncio.create_task(
            run_client(since, ready, start)
        )
        for _ in range(TOTAL_CLIENTS)
    ]

    try:

        for _ in range(TOTAL_CLIENTS):

            await asyncio.wait_for(
                ready.get(),
                timeout=60,
            )

        print("All 50 clients connected.")
        print("Measuring live broadcast latency...")

        start_time = time.time()
        start.set()

        results = await asyncio.wait_for(
            asyncio.gather(*tasks),
            timeout=300,
        )

    finally:

        for task in tasks:
            if not task.done():
                task.cancel()

        await asyncio.gather(
            *tasks,
            return_exceptions=True,
        )

    latencies = sorted(
        latency
        for result in results
        for latency in result
    )

    p95 = statistics.quantiles(
        latencies,
        n=100,
        method="inclusive",
    )[94]

    print("\n" + "=" * 60)
    print("BROADCAST LATENCY RESULTS")
    print("=" * 60)

    print(f"Clients: {TOTAL_CLIENTS}")
    print(f"Samples: {len(latencies)}")

    print(f"Minimum: {min(latencies):.2f} ms")
    print(f"Average: {statistics.mean(latencies):.2f} ms")
    print(f"Median: {statistics.median(latencies):.2f} ms")
    print(f"P95: {p95:.2f} ms")
    print(f"Maximum: {max(latencies):.2f} ms")

    assert len(latencies) == (
        TOTAL_CLIENTS * MESSAGES_PER_CLIENT
    )

    assert min(latencies) >= 0

    assert max(latencies) < 1000, (
        "Sub-second latency requirement failed"
    )

    print("\nLATENCY TEST PASSED")
    print("All measured deliveries below 1 second")


if __name__ == "__main__":
    asyncio.run(main())
