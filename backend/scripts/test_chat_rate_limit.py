import asyncio
import json
import time

from uuid import uuid4
from secrets import token_urlsafe
from urllib.request import Request, urlopen
from urllib.error import HTTPError


BASE_URL = "http://127.0.0.1:8000"


def api_request(path, method="GET", data=None, token=None):

    headers = {
        "Content-Type": "application/json"
    }

    if token:
        headers["Authorization"] = f"Bearer {token}"

    body = json.dumps(data).encode() if data is not None else None

    request = Request(
        f"{BASE_URL}{path}",
        data=body,
        headers=headers,
        method=method,
    )

    try:
        with urlopen(request, timeout=40) as response:
            return response.status, json.load(response)

    except HTTPError as error:
        return error.code, json.load(error)


async def main():

    print("Starting chat rate-limit integration test...")

    # Create a fresh fan account.
    status, auth = await asyncio.to_thread(
        api_request,
        "/api/auth/signup",
        "POST",
        {
            "name": "Chat Rate Test Fan",
            "email": f"chat.{uuid4().hex[:10]}@example.com",
            "password": token_urlsafe(24),
        },
    )

    assert status == 201, auth

    token = auth["token"]

    print("Test fan created successfully.")
    print("Sending six concurrent chat requests...")

    started_at = time.perf_counter()

    results = await asyncio.gather(
        *[
            asyncio.to_thread(
                api_request,
                "/api/matches/demo/chat",
                "POST",
                {
                    "text": f"Great cricket match! Message {i + 1}"
                },
                token,
            )
            for i in range(6)
        ]
    )

    elapsed = time.perf_counter() - started_at

    for index, (status, response) in enumerate(
        results, start=1
    ):
        print(f"Request {index}: HTTP {status}")

        if status != 201:
            print(response)

    status_codes = [
        status for status, _ in results
    ]

    print("\nAccepted:", status_codes.count(201))
    print("Rate limited:", status_codes.count(429))
    print(f"Total processing time: {elapsed:.3f}s")

    assert status_codes.count(201) == 5, results
    assert status_codes.count(429) == 1, results

    print("\nCHAT RATE LIMIT TEST PASSED")


if __name__ == "__main__":
    asyncio.run(main())