import asyncio
import time

from unittest.mock import patch

from app.db.session import engine

from app.services.ai_service import AIServiceError

from app.services.innings_statistics_service import (
    get_completed_innings_statistics,
)

from app.services.innings_summary_service import (
    generate_innings_summary,
    build_fallback_highlights,
    validate_highlights,
)

async def main():

    try:

        statistics = (
            await get_completed_innings_statistics(
                match_id="demo",
                cycle=7,
                innings_number=2,
            )
        )

        assert statistics is not None

        print("=" * 60)
        print("AI INNINGS SUMMARY TEST")
        print("=" * 60)

        # Test real AI generation.

        start = time.perf_counter()

        highlights, status = (
            await generate_innings_summary(
                statistics
            )
        )

        elapsed = time.perf_counter() - start

        print("\nStatus:", status)

        for index, highlight in enumerate(
            highlights,
            start=1,
        ):

            print(f"{index}. {highlight}")

        print(f"\nAI latency: {elapsed:.3f}s")

        assert len(highlights) == 3

        validate_highlights(highlights)

        print("Highlight structure: PASSED")

        # Test deterministic fallback.

        fallback = build_fallback_highlights(
            statistics
        )

        assert len(fallback) == 3
        assert "Travis Head" in fallback[0]
        assert "76" in fallback[0]
        assert "Ravindra Jadeja" in fallback[1]
        assert "12 runs" in fallback[2]

        print("Fallback factual accuracy: PASSED")

        # Simulate AI provider failure.

        with patch(
            "app.services.innings_summary_service.generate_text",
            side_effect=AIServiceError(
                "Simulated AI outage"
            ),
        ):

            failed_highlights, failed_status = (
                await generate_innings_summary(
                    statistics
                )
            )

            assert failed_status == "failed"
            assert failed_highlights == fallback

        print("AI outage fallback: PASSED")

        # Simulate invalid AI output.

        with patch(
            "app.services.innings_summary_service.generate_text",
            return_value='{"highlights": ["Invalid"]}',
        ):

            invalid_highlights, invalid_status = (
                await generate_innings_summary(
                    statistics
                )
            )

            assert invalid_status == "failed"
            assert invalid_highlights == fallback

        print("Invalid AI response handling: PASSED")

        print("\n" + "=" * 60)

        if status != "generated":

            print(
                "Fallback tests passed, "
                "but live AI generation needs review."
            )

            raise SystemExit(1)

        print("AI INNINGS SUMMARY TEST PASSED")

    finally:

        await engine.dispose()

if __name__ == "__main__":

    asyncio.run(
        main(),
        loop_factory=asyncio.SelectorEventLoop,
    )
