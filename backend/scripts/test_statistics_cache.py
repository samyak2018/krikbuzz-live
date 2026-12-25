import asyncio
import time

from app.db.session import engine

from app.core.statistics_cache import statistics_cache

from app.services.cached_statistics_service import (
    get_cached_match_statistics,
)

async def main():

    try:

        await statistics_cache.clear()

        print("Starting statistics cache benchmark...")
        print("=" * 60)

        # Cold cache.

        start = time.perf_counter()

        first = await get_cached_match_statistics(
            "demo"
        )

        cold_latency = time.perf_counter() - start

        assert first is not None

        print(f"Cold cache: {cold_latency:.3f}s")
        print("Sequence:", first["lastSeq"])

        # Warm cache.

        warm_latencies = []

        for attempt in range(1, 6):

            start = time.perf_counter()

            cached = await get_cached_match_statistics(
                "demo"
            )

            elapsed = time.perf_counter() - start

            assert cached == first

            warm_latencies.append(elapsed)

            print(
                f"Cache hit {attempt}: "
                f"{elapsed:.3f}s"
            )

        average = (
            sum(warm_latencies)
            / len(warm_latencies)
        )

        improvement = (
            (cold_latency - average)
            / cold_latency
        ) * 100

        print("\n" + "=" * 60)

        print(f"Cold latency: {cold_latency:.3f}s")
        print(f"Average warm latency: {average:.3f}s")
        print(f"Latency reduction: {improvement:.2f}%")
        print(f"Speed multiplier: {cold_latency / average:.2f}x")

        # Verify sequence mismatch protection.

        stale = await statistics_cache.get(
            match_id="demo",
            sequence=first["lastSeq"] + 1,
        )

        assert stale is None

        print("\nSequence mismatch protection: PASSED")

        # Verify explicit invalidation.

        await statistics_cache.invalidate("demo")

        assert await statistics_cache.get(
            match_id="demo",
            sequence=first["lastSeq"],
        ) is None

        print("Cache invalidation: PASSED")

        print("\nSTATISTICS CACHE TEST PASSED")

    finally:

        await statistics_cache.clear()
        await engine.dispose()

if __name__ == "__main__":

    asyncio.run(
        main(),
        loop_factory=asyncio.SelectorEventLoop,
    )