import asyncio
import time

from unittest.mock import AsyncMock, patch

from app.core.commentary_queue import (
    commentary_queue,
    enqueue_commentary,
)

from app.workers.commentary_worker import (
    run_commentary_worker,
)


async def main():

    ai_started = asyncio.Event()
    ai_finished = asyncio.Event()

    async def slow_ai_job(job):

        print(f"AI processing started | Seq: {job.seq}")

        ai_started.set()

        await asyncio.sleep(10)

        ai_finished.set()

        print(f"AI processing finished | Seq: {job.seq}")

    with patch(
        "app.workers.commentary_worker.process_commentary_job",
        new=AsyncMock(side_effect=slow_ai_job),
    ):

        worker = asyncio.create_task(
            run_commentary_worker()
        )

        try:

            assert enqueue_commentary("demo", 1)

            await asyncio.wait_for(
                ai_started.wait(),
                timeout=2,
            )

            start = time.perf_counter()

            for seq in range(2, 6):

                assert enqueue_commentary("demo", seq)

                print(f"Producer submitted ball | Seq: {seq}")

                await asyncio.sleep(0.5)

            elapsed = time.perf_counter() - start

            assert not ai_finished.is_set()

            assert elapsed < 5

            assert commentary_queue.qsize() == 4

            print(f"\nProducer execution: {elapsed:.3f}s")
            print("Simulated AI processing: 10s")

            print("\nNon-blocking queue: PASSED")
            print("Producer independence: PASSED")
            print("Background processing: PASSED")

        finally:

            worker.cancel()

            await asyncio.gather(
                worker,
                return_exceptions=True,
            )

            while not commentary_queue.empty():

                commentary_queue.get_nowait()
                commentary_queue.task_done()

            await commentary_queue.join()

    print("\nASYNC COMMENTARY TEST PASSED")


if __name__ == "__main__":
    asyncio.run(main())