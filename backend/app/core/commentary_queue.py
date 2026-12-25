import asyncio
import logging

from dataclasses import dataclass


logger = logging.getLogger(__name__)


COMMENTARY_QUEUE_SIZE = 500


@dataclass(frozen=True, slots=True)
class CommentaryJob:

    match_id: str
    seq: int


commentary_queue: asyncio.Queue[CommentaryJob] = (
    asyncio.Queue(
        maxsize=COMMENTARY_QUEUE_SIZE
    )
)


def enqueue_commentary(
    match_id: str,
    seq: int,
) -> bool:

    job = CommentaryJob(
        match_id=match_id,
        seq=seq,
    )

    try:

        commentary_queue.put_nowait(job)

        return True

    except asyncio.QueueFull:

        logger.warning(
            "Commentary queue full | Match: %s | Seq: %s",
            match_id,
            seq,
        )

        return False


def get_commentary_queue_size() -> int:

    return commentary_queue.qsize()