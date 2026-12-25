import asyncio

from app.core.commentary_queue import (
    commentary_queue,
    enqueue_commentary,
    get_commentary_queue_size,
    COMMENTARY_QUEUE_SIZE,
)


async def main():

    print("Starting commentary queue tests...")

    # Test 1: Job submission.
    assert enqueue_commentary("demo", 101)
    assert enqueue_commentary("demo", 102)
    assert enqueue_commentary("demo", 103)

    assert get_commentary_queue_size() == 3

    print("Job submission: PASSED")

    # Test 2: FIFO ordering.
    for expected_seq in [101, 102, 103]:

        job = await commentary_queue.get()

        assert job.match_id == "demo"
        assert job.seq == expected_seq

        commentary_queue.task_done()

    assert commentary_queue.empty()

    print("FIFO ordering: PASSED")

    # Test 3: Queue capacity.
    for seq in range(1, COMMENTARY_QUEUE_SIZE + 1):

        assert enqueue_commentary("demo", seq)

    assert commentary_queue.full()

    print("Queue capacity: PASSED")

    # Test 4: Backpressure.
    accepted = enqueue_commentary("demo", 9999)

    assert accepted is False

    print("Non-blocking overflow handling: PASSED")

    # Test 5: Queue cleanup.
    while not commentary_queue.empty():

        commentary_queue.get_nowait()
        commentary_queue.task_done()

    await commentary_queue.join()

    assert get_commentary_queue_size() == 0

    print("Queue cleanup: PASSED")

    print("\nCOMMENTARY QUEUE TEST PASSED")


if __name__ == "__main__":
    asyncio.run(main())