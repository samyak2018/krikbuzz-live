import asyncio
import json
import time

from uuid import uuid4
from secrets import token_urlsafe

import websockets

from scripts.test_chat_rate_limit import api_request


async def main():

    print("Starting live chat WebSocket test...")

    # Create a fresh fan account.
    status, auth = await asyncio.to_thread(
        api_request,
        "/api/auth/signup",
        "POST",
        {
            "name": "Live Chat Test Fan",
            "email": f"livechat.{uuid4().hex[:10]}@example.com",
            "password": token_urlsafe(24),
        },
    )

    assert status == 201, auth

    token = auth["token"]

    # Retrieve current match sequence.
    status, match = await asyncio.to_thread(
        api_request,
        "/api/matches/demo",
    )

    assert status == 200, match

    last_seq = match["lastSeq"]

    ws_url = (
        "ws://127.0.0.1:8000/ws"
        f"?matchId=demo&since={last_seq}"
    )

    message_text = (
        f"Excellent cricket match! {uuid4().hex[:8]}"
    )

    async def receive_chat(ws):

        async with asyncio.timeout(30):

            while True:

                event = json.loads(await ws.recv())

                if (
                    event.get("type") == "chat"
                    and event.get("text") == message_text
                ):
                    return event

    # Connect two independent WebSocket clients.
    async with websockets.connect(ws_url) as client1:
        async with websockets.connect(ws_url) as client2:

            print("Client 1 connected.")
            print("Client 2 connected.")

            started_at = time.perf_counter()

            send_task = asyncio.to_thread(
                api_request,
                "/api/matches/demo/chat",
                "POST",
                {"text": message_text},
                token,
            )

            result, event1, event2 = await asyncio.gather(
                send_task,
                receive_chat(client1),
                receive_chat(client2),
            )

            status, response = result

            assert status == 201, response

            assert event1 == event2
            assert event1["id"] == response["id"]
            assert event1["matchId"] == "demo"
            assert event1["text"] == message_text

            elapsed = time.perf_counter() - started_at

            print("\nClient 1 received:")
            print(json.dumps(event1, indent=2))

            print("\nClient 2 received:")
            print(json.dumps(event2, indent=2))

            print(f"\nEnd-to-end time: {elapsed:.3f}s")

            print("\nLIVE CHAT WEBSOCKET TEST PASSED")
            print("Both clients received the same message.")


if __name__ == "__main__":
    asyncio.run(main())