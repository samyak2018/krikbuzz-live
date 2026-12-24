import asyncio

from fastapi import HTTPException
from app.core.rate_limiter import SlidingWindowRateLimiter


async def main():

    limiter = SlidingWindowRateLimiter(
        max_requests=5,
        window_seconds=10,
    )

    async def send_request(user_id):

        try:
            await limiter.check(user_id)
            return 200

        except HTTPException as exc:
            return exc.status_code

    # Send six concurrent requests.
    results = await asyncio.gather(
        *[
            send_request("test-user")
            for _ in range(6)
        ]
    )

    print("Concurrent results:", results)

    assert results.count(200) == 5
    assert results.count(429) == 1

    print("Concurrent rate limiting: PASSED")

    # Verify another user is unaffected.
    assert await send_request("another-user") == 200

    print("User isolation: PASSED")

    print("Waiting for rate limit window to expire...")

    await asyncio.sleep(10.1)

    assert await send_request("test-user") == 200

    print("Window expiration: PASSED")

    print("\nRATE LIMITER TEST PASSED")


if __name__ == "__main__":
    asyncio.run(main())