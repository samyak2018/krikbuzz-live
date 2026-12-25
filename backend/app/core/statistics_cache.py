import asyncio
import time

from copy import deepcopy
from dataclasses import dataclass


CACHE_TTL_SECONDS = 30
MAX_CACHE_ENTRIES = 100


@dataclass(slots=True)
class StatisticsCacheEntry:

    sequence: int
    data: dict
    expires_at: float


class StatisticsCache:

    def __init__(self):

        self._entries: dict[
            str,
            StatisticsCacheEntry
        ] = {}

        self._lock = asyncio.Lock()

    async def get(
        self,
        match_id: str,
        sequence: int,
    ) -> dict | None:

        async with self._lock:

            entry = self._entries.get(match_id)

            if entry is None:
                return None

            if time.monotonic() >= entry.expires_at:

                self._entries.pop(match_id, None)

                return None

            if entry.sequence != sequence:
                return None

            return deepcopy(entry.data)

    async def set(
        self,
        match_id: str,
        sequence: int,
        data: dict,
    ):

        async with self._lock:

            now = time.monotonic()

            expired = [
                key
                for key, entry in self._entries.items()
                if entry.expires_at <= now
            ]

            for key in expired:

                self._entries.pop(key, None)

            existing = self._entries.get(match_id)

            # Do not overwrite a newer match snapshot.

            if (
                existing is not None
                and existing.sequence > sequence
            ):
                return

            if (
                match_id not in self._entries
                and len(self._entries) >= MAX_CACHE_ENTRIES
            ):

                oldest_key = min(
                    self._entries,
                    key=lambda key: (
                        self._entries[key].expires_at
                    ),
                )

                self._entries.pop(oldest_key, None)

            self._entries[match_id] = (
                StatisticsCacheEntry(
                    sequence=sequence,
                    data=deepcopy(data),
                    expires_at=now + CACHE_TTL_SECONDS,
                )
            )

    async def invalidate(
        self,
        match_id: str,
    ):

        async with self._lock:

            self._entries.pop(match_id, None)

    async def clear(self):

        async with self._lock:

            self._entries.clear()

    async def size(self) -> int:

        async with self._lock:

            return len(self._entries)


statistics_cache = StatisticsCache()