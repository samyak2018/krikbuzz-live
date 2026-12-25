import asyncio
import json
import time

from app.db.session import (
    AsyncSessionLocal,
    engine,
)

from app.services.statistics_service import (
    get_match_statistics,
    safe_rate,
)

async def main():

    print("Starting match statistics tests...")
    print("=" * 60)

    try:

        start = time.perf_counter()

        async with AsyncSessionLocal() as db:

            statistics = await get_match_statistics(
                db=db,
                match_id="demo",
            )

        elapsed = time.perf_counter() - start

        assert statistics is not None
        assert statistics["matchId"] == "demo"

        print("Match:", statistics["title"])
        print("Cycle:", statistics["cycle"])
        print("Last sequence:", statistics["lastSeq"])
        print("Current innings:", statistics["currentInnings"])

        assert statistics["innings"]

        for innings in statistics["innings"]:

            print("\n" + "=" * 60)

            print("Innings:", innings["innings"])
            print("Batting team:", innings["battingTeam"])
            print("Bowling team:", innings["bowlingTeam"])

            print(
                f"Score: {innings['totalRuns']}/"
                f"{innings['wickets']}"
            )

            print("Overs:", innings["overs"])
            print("Run rate:", innings["runRate"])
            print("Extras:", innings["extras"])

            batting = innings["battingStatistics"]
            bowling = innings["bowlingStatistics"]

            # Verify batting totals.

            batting_runs = sum(
                player["runs"]
                for player in batting
            )

            assert (
                batting_runs + innings["extras"]
                == innings["totalRuns"]
            ), "Batting runs reconciliation failed"

            print("\nBatting runs reconciliation: PASSED")

            # Verify bowling deliveries.

            bowling_balls = sum(
                player["legalBalls"]
                for player in bowling
            )

            assert (
                bowling_balls == innings["legalBalls"]
            ), "Bowling legal balls reconciliation failed"

            print("Bowling legal balls reconciliation: PASSED")

            # Verify bowling wickets.

            bowling_wickets = sum(
                player["wickets"]
                for player in bowling
            )

            assert (
                bowling_wickets <= innings["wickets"]
            ), "Bowling wickets reconciliation failed"

            print("Bowling wickets reconciliation: PASSED")

            # Verify batting strike rates.

            for player in batting:

                expected = safe_rate(
                    player["runs"],
                    player["ballsFaced"],
                    100,
                )

                assert player["strikeRate"] == expected

            print("Batting strike rates: PASSED")

            # Verify bowling economy.

            for player in bowling:

                expected = safe_rate(
                    player["runsConceded"],
                    player["legalBalls"],
                    6,
                )

                assert player["economy"] == expected

            print("Bowling economy: PASSED")

            # Verify recent delivery ordering.

            deliveries = innings["recentDeliveries"]

            sequences = [
                ball["seq"]
                for ball in deliveries
            ]

            assert len(deliveries) <= 6
            assert sequences == sorted(set(sequences))

            print("Recent delivery ordering: PASSED")

            # Verify chase analysis.

            chase = innings["chase"]

            if chase is not None:

                assert chase["runsRequired"] == max(
                    0,
                    chase["target"] - innings["totalRuns"],
                )

                assert chase["ballsRemaining"] == max(
                    0,
                    statistics["oversPerInnings"] * 6
                    - innings["legalBalls"],
                )

                assert chase["wicketsRemaining"] == max(
                    0,
                    10 - innings["wickets"],
                )

                print("Chase analysis: PASSED")

            else:

                print("Chase analysis: NOT APPLICABLE")

            print("\nBATTING SCORECARD")

            for player in batting:

                print(
                    f"{player['playerName']} | "
                    f"Runs: {player['runs']} | "
                    f"Balls: {player['ballsFaced']} | "
                    f"SR: {player['strikeRate']}"
                )

            print("\nBOWLING SCORECARD")

            for player in bowling:

                print(
                    f"{player['playerName']} | "
                    f"Overs: {player['overs']} | "
                    f"Runs: {player['runsConceded']} | "
                    f"Wickets: {player['wickets']} | "
                    f"Economy: {player['economy']}"
                )

        # Verify nonexistent match handling.

        async with AsyncSessionLocal() as db:

            missing = await get_match_statistics(
                db=db,
                match_id="nonexistent-test-match",
            )

        assert missing is None

        print("\nUnknown match handling: PASSED")

        # Verify zero denominator handling.

        assert safe_rate(10, 0, 100) is None
        assert safe_rate(0, 6, 100) == 0.0
        assert safe_rate(25, 20, 100) == 125.0
        assert safe_rate(24, 18, 6) == 8.0

        print("Safe calculations: PASSED")

        print("\n" + "=" * 60)

        print("COMPLETE MATCH CONTEXT")

        print(
            json.dumps(
                statistics,
                indent=2,
                ensure_ascii=False,
            )
        )

        print("\n" + "=" * 60)

        print(f"Statistics retrieval latency: {elapsed:.3f}s")

        print("\nMATCH STATISTICS TEST PASSED")

    finally:

        await engine.dispose()

if __name__ == "__main__":

    asyncio.run(
        main(),
        loop_factory=asyncio.SelectorEventLoop,
    )