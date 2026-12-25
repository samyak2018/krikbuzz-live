import asyncio
import logging
import time

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.match import Match

from app.core.statistics_cache import statistics_cache

from app.services.statistics_service import (
    get_match_statistics,
)


logger = logging.getLogger(__name__)

refresh_lock = asyncio.Lock()


# =====================================================
# GET LATEST MATCH SEQUENCE
# =====================================================

async def get_latest_sequence(
    match_id: str,
) -> int | None:

    async with AsyncSessionLocal() as db:

        result = await db.execute(
            select(Match.last_seq).where(
                Match.id == match_id
            )
        )

        return result.scalar_one_or_none()


# =====================================================
# CACHED MATCH STATISTICS
# =====================================================

async def get_cached_match_statistics(
    match_id: str,
) -> dict | None:

    start = time.perf_counter()

    sequence = await get_latest_sequence(match_id)

    if sequence is None:
        return None

    cached = await statistics_cache.get(
        match_id=match_id,
        sequence=sequence,
    )

    if cached is not None:

        logger.info(
            "Statistics CACHE HIT | Match: %s | "
            "Seq: %s | Latency: %.3fs",
            match_id,
            sequence,
            time.perf_counter() - start,
        )

        return cached

    # Prevent concurrent duplicate cache refreshes.

    async with refresh_lock:

        sequence = await get_latest_sequence(match_id)

        if sequence is None:
            return None

        cached = await statistics_cache.get(
            match_id=match_id,
            sequence=sequence,
        )

        if cached is not None:
            return cached

        # Use a fresh database session for
        # repeatable-read statistics retrieval.

        async with AsyncSessionLocal() as db:

            statistics = await get_match_statistics(
                db=db,
                match_id=match_id,
            )

        if statistics is None:
            return None

        await statistics_cache.set(
            match_id=match_id,
            sequence=statistics["lastSeq"],
            data=statistics,
        )

        logger.info(
            "Statistics CACHE MISS | Match: %s | "
            "Seq: %s | Latency: %.3fs",
            match_id,
            statistics["lastSeq"],
            time.perf_counter() - start,
        )

        return statistics