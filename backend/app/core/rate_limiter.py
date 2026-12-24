import asyncio
import math
import time

from collections import deque

from fastapi import HTTPException


class SlidingWindowRateLimiter:

    def __init__(
        self,
        max_requests: int = 5,
        window_seconds: float = 10.0,
    ):

        self.max_requests = max_requests
        self.window_seconds = window_seconds

        self.requests: dict[str, deque[float]] = {}

        self.lock = asyncio.Lock()

        self.last_cleanup = time.monotonic()

    def cleanup(self, now: float):

        cutoff = now - self.window_seconds

        expired_keys = []

        for key, timestamps in self.requests.items():

            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if not timestamps:
                expired_keys.append(key)

        for key in expired_keys:
            del self.requests[key]

    async def check(self, key: str):

        async with self.lock:

            now = time.monotonic()

            if now - self.last_cleanup >= 60:

                self.cleanup(now)
                self.last_cleanup = now

            timestamps = self.requests.setdefault(
                key, deque()
            )

            cutoff = now - self.window_seconds

            # Remove expired requests.
            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            # Reject excessive requests.
            if len(timestamps) >= self.max_requests:

                retry_after = max(
                    1,
                    math.ceil(
                        timestamps[0]
                        + self.window_seconds
                        - now
                    ),
                )

                raise HTTPException(
                    status_code=429,
                    detail="Too many messages. Try again shortly.",
                    headers={
                        "Retry-After": str(retry_after)
                    },
                )

            timestamps.append(now)


chat_rate_limiter = SlidingWindowRateLimiter(
    max_requests=5,
    window_seconds=10.0,
)