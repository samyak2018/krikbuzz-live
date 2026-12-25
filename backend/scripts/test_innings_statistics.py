import asyncio
import json
import time

from sqlalchemy import select

from app.db.session import (
    AsyncSessionLocal,
    engine,
)

from app.models.innings import Innings

from app.services.innings_statistics_service import (
    get_completed_innings_statistics,
)

async def main():

    try:

        # Find the latest completed demo innings.

        async with AsyncSessionLocal() as db:

            result = await db.execute(
                select(
                    Innings.cycle_number,
                    Innings.innings_number,
                )
                .where(
                    Innings.match_id == "demo",
                    Innings.is_completed.is_(True),
                )
                .order_by(
                    Innings.cycle_number.desc(),
                    Innings.innings_number.desc(),
                )
                .limit(1)
            )

            row = result.one_or_none()

        assert row is not None, (
            "No completed demo innings found"
        )

        cycle, innings_number = row

        print("=" * 60)
        print("COMPLETED INNINGS STATISTICS TEST")
        print("=" * 60)

        print("Match: demo")
        print("Cycle:", cycle)
        print("Innings:", innings_number)

        start = time.perf_counter()

        statistics = await get_completed_innings_statistics(
            match_id="demo",
            cycle=cycle,
            innings_number=innings_number,
        )

        elapsed = time.perf_counter() - start

        assert statistics is not None

        print(
            json.dumps(
                statistics,
                indent=2,
                ensure_ascii=False,
            )
        )

        # Validate completed innings identity.

        assert statistics["isCompleted"] is True
        assert statistics["cycle"] == cycle
        assert statistics["innings"] == innings_number

        print("\nInnings identity validation: PASSED")

        # Validate batting totals.

        batting_runs = sum(
            player["runs"]
            for player in statistics["battingStatistics"]
        )

        assert (
            batting_runs + statistics["extras"]
            == statistics["totalRuns"]
        )

        print("Batting reconciliation: PASSED")

        # Validate legal delivery totals.

        bowling_balls = sum(
            player["legalBalls"]
            for player in statistics["bowlingStatistics"]
        )

        assert bowling_balls == statistics["legalBalls"]

        print("Bowling reconciliation: PASSED")

        # Verify missing match handling.

        missing = await get_completed_innings_statistics(
            match_id="invalid-match",
            cycle=1,
            innings_number=1,
        )

        assert missing is None

        print("Invalid match handling: PASSED")

        # Verify nonexistent cycle handling.

        missing_cycle = (
            await get_completed_innings_statistics(
                match_id="demo",
                cycle=999999999,
                innings_number=1,
            )
        )

        assert missing_cycle is None

        print("Invalid cycle handling: PASSED")

        print(f"\nRetrieval latency: {elapsed:.3f}s")

        print("\nCOMPLETED INNINGS STATISTICS TEST PASSED")

    finally:

        await engine.dispose()

if __name__ == "__main__":

    asyncio.run(
        main(),
        loop_factory=asyncio.SelectorEventLoop,
    )