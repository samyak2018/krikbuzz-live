
import asyncio
import json
import time

import httpx
import websockets


BASE_URL = "http://127.0.0.1:8000"
WS_URL = "ws://127.0.0.1:8000/ws"


async def main():

    print("Starting live commentary test...")

    async with httpx.AsyncClient(timeout=30.0) as client:

        response = await client.get(
            f"{BASE_URL}/api/matches/demo"
        )

        response.raise_for_status()

        match = response.json()
        last_seq = match["lastSeq"]

        print("Starting sequence:", last_seq)

        async with websockets.connect(
            f"{WS_URL}?matchId=demo&since={last_seq}"
        ) as websocket:

            print("WebSocket connected successfully.")
            print("Generate one ball using Swagger UI.")

            received_balls = {}

            async with asyncio.timeout(120):

                while True:

                    raw = await websocket.recv()
                    message = json.loads(raw)

                    if message["type"] == "ball":

                        seq = message["seq"]

                        # Validate instant factual commentary.
                        assert message["commentary"], (
                            "Missing instant commentary"
                        )

                        assert message["commentaryStatus"] in {
                            "pending",
                            "generated",
                            "fallback",
                            "failed",
                        }

                        print("Instant commentary: PASSED")

                        received_balls[seq] = (
                            time.perf_counter()
                        )

                        print(
                            f"\nBALL | Seq: {seq} | "
                            f"Score: {message['totalRuns']}/"
                            f"{message['wickets']}"
                        )

                    elif message["type"] == "commentary":

                        seq = message["ballSeq"]

                        if seq not in received_balls:
                            continue

                        elapsed = (
                            time.perf_counter()
                            - received_balls[seq]
                        )

                        print("\nCOMMENTARY EVENT RECEIVED")

                        print(
                            json.dumps(message, indent=2)
                        )

                        assert message["commentary"]

                        assert message["commentaryStatus"] in {
                            "generated",
                            "fallback",
                            "failed",
                        }

                        assert "seq" not in message

                        # Verify database persistence.
                        history = await client.get(
                            f"{BASE_URL}/api/matches/demo/balls",
                            params={"since": seq - 1},
                        )

                        history.raise_for_status()

                        ball = next(
                            item
                            for item in history.json()["balls"]
                            if item["seq"] == seq
                        )

                        assert (
                            ball["commentary"]
                            == message["commentary"]
                        )

                        # Verify persisted commentary status.
                        assert (
                            ball["commentaryStatus"]
                            == message["commentaryStatus"]
                        ), "Commentary status mismatch"

                        print("\nDatabase persistence: PASSED")
                        print("Commentary status: PASSED")
                        print("Sequence reference: PASSED")
                        print("WebSocket delivery: PASSED")

                        print(
                            f"Commentary delay: {elapsed:.3f}s"
                        )

                        if message["commentaryStatus"] == "generated":
                            print("AI generation: PASSED")
                        else:
                            print(
                                "Fallback delivered; "
                                "AI generation not verified."
                            )

                        print(
                            "\nLIVE COMMENTARY PIPELINE TEST PASSED"
                        )

                        return


if __name__ == "__main__":
    asyncio.run(main())
