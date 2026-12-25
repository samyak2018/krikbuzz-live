import asyncio
import json
import time

from sqlalchemy import select, func

from app.db.session import (
    AsyncSessionLocal,
    engine,
)

from app.models.innings_summary import InningsSummary

from app.core.summary_queue import SummaryJob

from app.services.ai_service import close_ai_client

from app.workers.summary_worker import (
    process_summary_job,
)


async def main():

    try:

        job = SummaryJob(
            match_id="demo",
            cycle=7,
            innings_number=2,
        )

        print("=" * 60)
        print("SUMMARY WORKER TEST")
        print("=" * 60)

        start = time.perf_counter()

        await process_summary_job(job)

        elapsed = time.perf_counter() - start

        print(f"Processing latency: {elapsed:.3f}s")

        # Verify persisted summary.

        async with AsyncSessionLocal() as db:

            result = await db.execute(
                select(InningsSummary)
                .where(
                    InningsSummary.innings_id == 14
                )
            )

            summary = result.scalar_one_or_none()

            assert summary is not None

            assert summary.status in (
                "generated",
                "failed",
            )

            assert len(summary.highlights) == 3

            summary_id = summary.id

            original_highlights = list(
                summary.highlights
            )

            print("\nPersisted summary:")

            print(
                json.dumps(
                    {
                        "id": summary.id,
                        "inningsId": summary.innings_id,
                        "status": summary.status,
                        "model": summary.model_name,
                        "highlights": summary.highlights,
                    },
                    indent=2,
                    ensure_ascii=False,
                )
            )

        print("\nDatabase persistence: PASSED")

        # Process the same innings again.

        await process_summary_job(job)

        async with AsyncSessionLocal() as db:

            result = await db.execute(
                select(func.count())
                .select_from(InningsSummary)
                .where(
                    InningsSummary.innings_id == 14
                )
            )

            count = result.scalar_one()

            assert count == 1

            result = await db.execute(
                select(InningsSummary)
                .where(
                    InningsSummary.innings_id == 14
                )
            )

            repeated = result.scalar_one()

            assert repeated.id == summary_id

            assert (
                repeated.highlights
                == original_highlights
            )

        print("Duplicate protection: PASSED")
        print("Existing summary preservation: PASSED")

        print("\nSUMMARY WORKER TEST PASSED")

    finally:

        try:

            await close_ai_client()

        finally:

            await engine.dispose()


if __name__ == "__main__":

    asyncio.run(
        main(),
        loop_factory=asyncio.SelectorEventLoop,
    )