import asyncio
import sys
import time
import statistics

from sqlalchemy import text
from app.db.session import engine


async def main():

    latencies = []

    try:
        start = time.perf_counter()

        async with engine.connect() as conn:

            connection_time = time.perf_counter() - start

            print("=" * 50)
            print("DATABASE CONNECTION BENCHMARK")
            print("=" * 50)

            print(f"Connection time: {connection_time:.3f}s")

            for i in range(10):

                start = time.perf_counter()

                await conn.execute(text("SELECT 1"))

                elapsed = time.perf_counter() - start

                latencies.append(elapsed)

                print(f"Query {i + 1}: {elapsed:.3f}s")

        print("\nBENCHMARK RESULTS")
        print("-" * 50)

        print(f"Average: {statistics.mean(latencies):.3f}s")
        print(f"Minimum: {min(latencies):.3f}s")
        print(f"Maximum: {max(latencies):.3f}s")
        print(f"Median: {statistics.median(latencies):.3f}s")

    finally:
        await engine.dispose()


if __name__ == "__main__":

    if sys.platform == "win32":
        asyncio.set_event_loop_policy(
            asyncio.WindowsSelectorEventLoopPolicy()
        )

    asyncio.run(main())