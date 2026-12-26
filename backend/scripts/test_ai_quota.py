import asyncio

from app.core.redis_client import (
    initialize_redis,
    close_redis,
    get_redis,
)

from app.core.ai_quota import (
    reserve_ai_request,
    get_quota_keys,
    set_model_cooldown,
    MODEL_LIMITS,
    AIQuotaError,
)


TEST_MODEL = "krikbuzz-quota-test"


async def main():

    await initialize_redis()

    client = get_redis()

    if client is None:
        raise RuntimeError("Redis is not enabled")

    MODEL_LIMITS[TEST_MODEL] = (3, 5)

    keys = get_quota_keys(TEST_MODEL)

    async def attempt():

        try:

            await reserve_ai_request(TEST_MODEL)

            return True

        except AIQuotaError:

            return False

    try:

        await client.delete(*keys)

        print("\nTEST 1: Concurrent minute limit")

        results = await asyncio.gather(
            *[attempt() for _ in range(10)]
        )

        accepted = sum(results)
        rejected = len(results) - accepted

        print("Accepted:", accepted)
        print("Rejected:", rejected)

        assert accepted == 3

        print("PASS")

        print("\nTEST 2: Daily limit")

        await client.delete(keys[0])

        results = await asyncio.gather(
            *[attempt() for _ in range(5)]
        )

        accepted = sum(results)

        print("Accepted:", accepted)

        assert accepted == 2

        print("PASS")

        print("\nTEST 3: Shared cooldown")

        await client.delete(*keys)

        await set_model_cooldown(
            TEST_MODEL,
            30,
        )

        result = await attempt()

        assert result is False

        print("PASS")

        print("\nALL AI QUOTA TESTS PASSED")

    finally:

        await client.delete(*keys)

        MODEL_LIMITS.pop(TEST_MODEL, None)

        await close_redis()


if __name__ == "__main__":
    asyncio.run(main())