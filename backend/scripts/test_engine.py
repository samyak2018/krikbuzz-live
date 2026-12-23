
import asyncio
import sys
import time

from app.db.session import engine
from app.services.cricket_engine import simulate_ball


async def main():
    timings = []

    try:
        for _ in range(10):
            start = time.perf_counter()

            ball = await simulate_ball("demo")

            elapsed = time.perf_counter() - start
            timings.append(elapsed)

            print(
                f"SEQ: {ball['seq']} | "
                f"Score: {ball['totalRuns']}/"
                f"{ball['wickets']} | "
                f"Overs: {ball['overs']} | "
                f"Time: {elapsed:.3f}s"
            )

        print("-" * 50)
        print(f"Average: {sum(timings)/len(timings):.3f}s")
        print(f"Minimum: {min(timings):.3f}s")
        print(f"Maximum: {max(timings):.3f}s")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.run(
            main(),
            loop_factory=asyncio.SelectorEventLoop,
        )
    else:
        asyncio.run(main())
