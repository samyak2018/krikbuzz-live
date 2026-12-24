import asyncio
import json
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
        with urlopen(request, timeout=30) as response:
            return response.status, json.load(response)

    except HTTPError as error:
        return error.code, json.load(error)


async def test_concurrency():

    print("Starting concurrency test...")

    # Create a fresh fan account
    email = f"concurrency.{uuid4().hex[:10]}@example.com"

    status, auth = await asyncio.to_thread(
        api_request,
        "/api/auth/signup",
        "POST",
        {
            "name": "Concurrency Test Fan",
            "email": email,
            "password": token_urlsafe(24),
        },
    )

    assert status == 201, auth

    token = auth["token"]

    print("Test fan created successfully.")

    prediction = {
        "innings": 1,
        "over": 20,
        "bucket": "6-10",
    }

    print("Sending two concurrent predictions...")

    results = await asyncio.gather(
        asyncio.to_thread(
            api_request,
            "/api/matches/demo/predictions",
            "POST",
            prediction,
            token,
        ),
        asyncio.to_thread(
            api_request,
            "/api/matches/demo/predictions",
            "POST",
            prediction,
            token,
        ),
    )

    for index, (status, response) in enumerate(
        results, start=1
    ):
        print(f"\nRequest {index}: HTTP {status}")
        print(json.dumps(response, indent=2))

    status_codes = sorted(
        status for status, _ in results
    )

    assert status_codes == [201, 409], (
        f"Unexpected status codes: {status_codes}"
    )

    print("\nCONCURRENCY TEST PASSED")
    print("Only one prediction was accepted.")
    print("Duplicate concurrent request rejected.")


if __name__ == "__main__":
    asyncio.run(test_concurrency())