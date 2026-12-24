import asyncio
import json
from urllib.request import urlopen

import websockets


BASE_URL = "http://127.0.0.1:8000"
WS_URL = "ws://127.0.0.1:8000/ws"
MATCH_ID = "demo"


def get_match():
    with urlopen(
        f"{BASE_URL}/api/matches/{MATCH_ID}",
        timeout=10,
    ) as response:
        return json.load(response)


async def test_live_leaderboard():
    match = await asyncio.to_thread(get_match)
    last_seq = match["lastSeq"]

    url = f"{WS_URL}?matchId={MATCH_ID}&since={last_seq}"

    print("Connecting to WebSocket...")
    print(f"Starting sequence: {last_seq}")

    over_finished = False

    async with websockets.connect(url) as ws:
        print("WebSocket connected successfully.")

        async with asyncio.timeout(120):
            while True:
                message = json.loads(await ws.recv())
                event_type = message.get("type")

                if event_type == "ball":
                    seq = message["seq"]

                    assert seq == last_seq + 1, (
                        f"Sequence gap: {last_seq} -> {seq}"
                    )

                    last_seq = seq

                    print(
                        f"BALL | SEQ: {seq} | "
                        f"Score: {message['totalRuns']}/"
                        f"{message['wickets']} | "
                        f"Overs: {message['overs']}"
                    )

                    if (
                        message.get("overCompleted")
                        or message.get("inningsCompleted")
                    ):
                        over_finished = True
                        print("Over or innings completed.")

                elif event_type == "leaderboard":
                    print("\nLEADERBOARD EVENT RECEIVED")
                    print(json.dumps(message, indent=2))

                    assert message["matchId"] == MATCH_ID
                    assert isinstance(message["leaderboard"], list)
                    assert "seq" not in message

                    if over_finished:
                        print("\nLIVE LEADERBOARD TEST PASSED")
                        break


if __name__ == "__main__":
    asyncio.run(test_live_leaderboard())