import asyncio
import logging

from dataclasses import dataclass


logger = logging.getLogger(__name__)

SUMMARY_QUEUE_SIZE = 100


@dataclass(frozen=True, slots=True)
class SummaryJob:

    match_id: str
    cycle: int
    innings_number: int


summary_queue: asyncio.Queue[SummaryJob] = (
    asyncio.Queue(maxsize=SUMMARY_QUEUE_SIZE)
)


def enqueue_summary(
    match_id: str,
    cycle: int,
    innings_number: int,
) -> bool:

    job = SummaryJob(
        match_id=match_id,
        cycle=cycle,
        innings_number=innings_number,
    )

    try:

        summary_queue.put_nowait(job)

        return True

    except asyncio.QueueFull:

        logger.warning(
            "Summary queue full | Match: %s | "
            "Cycle: %s | Innings: %s",
            match_id,
            cycle,
            innings_number,
        )

        return False