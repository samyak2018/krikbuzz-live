import asyncio

from uuid import uuid4

from app.core.redis_client import (
    initialize_redis,
    close_redis,
    get_redis,
)

from app.core.ai_quota import (
    MODEL_LIMITS,
    FEATURE_LIMITS,
    AIQuotaError,
    reserve_ai_request,
    get_quota_keys,
    get_feature_quota_keys,
)


TEST_MODEL = f"quota-test-{uuid4().hex}"
TEST_FEATURE = f"commentary-test-{uuid4().hex}"


async def main():

    await initialize_redis()

    client = get_redis()

    if client is None:
        raise RuntimeError("Redis unavailable")

    MODEL_LIMITS[TEST_MODEL] = (9, 90)
    FEATURE_LIMITS[TEST_FEATURE] = (2, 3)

    model_keys = get_quota_keys(TEST_MODEL)

    feature_keys = get_feature_quota_keys(
        TEST_MODEL,
        TEST_FEATURE,
    )

    async def attempt():

        try:

            await reserve_ai_request(
                TEST_MODEL,
                feature=TEST_FEATURE,
            )

            return True

        except AIQuotaError:

            return False

    try:

        print("\nTEST 1: Feature minute limit")

        results = await asyncio.gather(
            *[attempt() for _ in range(5)]
        )

        assert sum(results) == 2

        print("Accepted:", sum(results))
        print("Rejected:", len(results) - sum(results))
        print("PASS")

        print("\nTEST 2: General AI remains available")

        await reserve_ai_request(TEST_MODEL)

        assert await client.zcard(model_keys[1]) == 3

        print("PASS")

        print("\nTEST 3: Feature daily limit")

        await client.delete(feature_keys[0])

        results = await asyncio.gather(
            *[attempt() for _ in range(5)]
        )

        assert sum(results) == 1

        print("PASS")

        print("\nTEST 4: Rejected requests consume no quota")

        assert await client.zcard(model_keys[1]) == 4
        assert await client.zcard(feature_keys[1]) == 3

        print("PASS")

        print("\nALL FEATURE QUOTA TESTS PASSED")

    finally:

        await client.delete(
            *model_keys,
            *feature_keys,
        )

        MODEL_LIMITS.pop(TEST_MODEL, None)
        FEATURE_LIMITS.pop(TEST_FEATURE, None)

        await close_redis()


if __name__ == "__main__":
    asyncio.run(main())