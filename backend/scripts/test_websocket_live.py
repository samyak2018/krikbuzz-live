
import asyncio
import json
import time
from urllib.request import urlopen

import websockets


HTTP_URL = "http://127.0.0.1:8000"
WS_URL = "ws://127.0.0.1:8000/ws"
MATCH_ID = "demo"


def get_latest_sequence():

    with urlopen(
        f"{HTTP_URL}/api/matches/{MATCH_ID}",
        timeout=30,
    ) as response:

        match = json.load(response)

        return match["lastSeq"]


async def receive_balls(since, count):

    uri = (
        f"{WS_URL}"
        f"?matchId={MATCH_ID}&since={since}"
    )

    last_seq = since
    previous_published_at = None
    received = 0
    intervals = []

    async with websockets.connect(uri) as websocket:

        print(f"Connected | Starting after SEQ: {since}")

        async with asyncio.timeout(count * 15 + 30):

            while received < count:

                raw = await asyncio.wait_for(
                    websocket.recv(),
                    timeout=30,
                )

                ball = json.loads(raw)

                if ball.get("type") != "ball":
                    continue

                seq = ball["seq"]

                assert seq == last_seq + 1, (
                    f"Sequence error: expected "
                    f"{last_seq + 1}, received {seq}"
                )

                published_at = ball.get("publishedAt")
                interval = None

                if published_at is not None:

                    if previous_published_at is not None:

                        interval = (
                            published_at
                            - previous_published_at
                        )

                        intervals.append(interval)

                    previous_published_at = published_at

                interval_text = (
                    f"{interval:.3f}s"
                    if interval is not None
                    else "N/A"
                )

                print(
                    f"SEQ: {seq} | "
                    f"Score: {ball['totalRuns']}/"
                    f"{ball['wickets']} | "
                    f"Overs: {ball['overs']} | "
                    f"Interval: {interval_text}"
                )

                last_seq = seq
                received += 1

    if intervals:

        print("\nDELIVERY CADENCE")
        print(f"Average: {sum(intervals)/len(intervals):.3f}s")
        print(f"Minimum: {min(intervals):.3f}s")
        print(f"Maximum: {max(intervals):.3f}s")

        if max(intervals) <= 3.0:
            print("Three-second cadence: PASSED")
        else:
            print("Three-second cadence: NOT MET")

    return last_seq
async def main():

    latest_seq = await asyncio.to_thread(
        get_latest_sequence
    )

    print(f"Current database sequence: {latest_seq}")

    print("\nTEST 1: LIVE STREAMING")
    print("-" * 60)

    last_seq = await receive_balls(
        since=latest_seq,
        count=20,
    )

    print("LIVE STREAMING PASSED")

    print("\nSimulating connection loss for 15 seconds...")

    await asyncio.sleep(15)

    current_seq = await asyncio.to_thread(
        get_latest_sequence
    )

    missed = current_seq - last_seq

    print(f"Last received sequence: {last_seq}")
    print(f"Current database sequence: {current_seq}")
    print(f"Missed deliveries: {missed}")

    assert missed > 0, "No deliveries generated while offline"

    print("\nTEST 2: RECONNECTION AND REPLAY")
    print("-" * 60)

    final_seq = await receive_balls(
        since=last_seq,
        count=missed + 3,
    )

    print("\nRECONNECTION TEST PASSED")
    print(f"Final sequence: {final_seq}")
    print("All missed deliveries recovered")
    print("No duplicate or missing sequences")
    print("\nALL TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
