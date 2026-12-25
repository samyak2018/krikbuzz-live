import asyncio
import time

from uuid import uuid4

from app.core.redis_client import (
    initialize_redis,
    close_redis,
)


async def main():

    start = time.perf_counter()

    client = await initialize_redis()

    if client is None:
        raise RuntimeError("Redis is disabled")

    key = f"krikbuzz:test:{uuid4().hex}"

    try:

        print("Redis initialization: PASSED")

        assert await client.ping()

        print("PING: PASSED")

        await client.set(
            key,
            "krikbuzz-live",
            ex=60,
        )

        print("SET: PASSED")

        value = await client.get(key)

        assert value == "krikbuzz-live"

        print("GET: PASSED")

        assert await client.delete(key) == 1

        print("DELETE: PASSED")

        print(
            f"Total time: "
            f"{time.perf_counter() - start:.3f}s"
        )

        print("\nREDIS ASYNC TEST PASSED")

    finally:

        await close_redis()


if __name__ == "__main__":

    asyncio.run(
        main(),
        loop_factory=asyncio.SelectorEventLoop,
    )