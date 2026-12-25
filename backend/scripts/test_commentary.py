import asyncio
import time

from unittest.mock import AsyncMock, patch

from app.services.commentary_service import (
    generate_ball_commentary,
)

from app.services.ai_service import (
    AIServiceError,
    close_ai_client,
)


BASE_BALL = {
    "seq": 101,
    "innings": 1,
    "over": 10,
    "delivery": 3,
    "runs": 6,
    "runsBatter": 6,
    "runsExtras": 0,
    "extraType": "none",
    "isLegal": True,
    "isWicket": False,
    "freeHit": False,
    "totalRuns": 86,
    "wickets": 2,
    "overs": "9.3",
    "runRate": 9.05,
    "target": None,
    "batterName": "Virat Kohli",
    "bowlerName": "Mitchell Starc",
}


async def main():

    print("Starting AI commentary tests...")

    cases = {
        "Six": BASE_BALL,

        "Wicket": {
            **BASE_BALL,
            "runs": 0,
            "runsBatter": 0,
            "isWicket": True,
            "wickets": 3,
            "totalRuns": 80,
        },

        "Dot ball": {
            **BASE_BALL,
            "runs": 0,
            "runsBatter": 0,
            "totalRuns": 80,
        },

        "Wide": {
            **BASE_BALL,
            "runs": 1,
            "runsBatter": 0,
            "runsExtras": 1,
            "extraType": "wide",
            "isLegal": False,
            "totalRuns": 81,
            "overs": "9.2",
            "runRate": 8.68,
        },
    }

    try:

        for name, ball in cases.items():

            started_at = time.perf_counter()

            commentary, status = (
                await generate_ball_commentary(ball)
            )

            elapsed = time.perf_counter() - started_at

            print("-" * 60)
            print("Event:", name)
            print("Commentary:", commentary)
            print("Status:", status)
            print(f"Latency: {elapsed:.3f}s")

            assert status == "generated"
            assert commentary
            assert len(commentary.split()) <= 35

        print("\nAI generation tests: PASSED")

        # Simulate an AI provider outage.
        with patch(
            "app.services.commentary_service.generate_text",
            new_callable=AsyncMock,
        ) as mock_ai:

            mock_ai.side_effect = AIServiceError(
                "Simulated AI failure"
            )

            commentary, status = (
                await generate_ball_commentary(BASE_BALL)
            )

            assert status == "failed"
            assert "Six runs!" in commentary
            assert "86/2" in commentary

            print("Fallback:", commentary)
            print("AI failure fallback: PASSED")

        print("\nCOMMENTARY SERVICE TEST PASSED")

    finally:

        await close_ai_client()


if __name__ == "__main__":
    asyncio.run(main())