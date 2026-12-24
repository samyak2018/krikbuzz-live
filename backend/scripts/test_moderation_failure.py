import asyncio

from types import SimpleNamespace
from uuid import uuid4
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException

from app.services.ai_service import AIServiceError
from app.services.moderation_service import moderate_message
from app.services.chat_service import send_chat_message


async def main():

    print("Starting AI failure handling tests...")

    # Test 1: AI provider unavailable.
    with patch(
        "app.services.moderation_service.generate_text",
        new_callable=AsyncMock,
    ) as mock_ai:

        mock_ai.side_effect = AIServiceError(
            "Simulated provider failure"
        )

        result = await moderate_message(
            "India will win today!"
        )

        assert result.status == "failed"

        print("AI provider failure: PASSED")

    # Test 2: Invalid AI response.
    with patch(
        "app.services.moderation_service.generate_text",
        new_callable=AsyncMock,
    ) as mock_ai:

        mock_ai.return_value = "Invalid JSON response"

        result = await moderate_message(
            "Great cricket match!"
        )

        assert result.status == "failed"

        print("Invalid AI response: PASSED")

    # Test 3: Chat service fails closed.
    user = SimpleNamespace(
        id=uuid4(),
        name="Failure Test Fan",
        role="fan",
    )

    with patch(
        "app.services.moderation_service.generate_text",
        new_callable=AsyncMock,
    ) as mock_ai, patch(
        "app.services.chat_service.manager.broadcast",
        new_callable=AsyncMock,
    ) as mock_broadcast:

        mock_ai.side_effect = AIServiceError(
            "Simulated provider outage"
        )

        try:

            await send_chat_message(
                match_id="demo",
                user=user,
                text="India will win!",
            )

        except HTTPException as exc:

            assert exc.status_code == 503

            print("HTTP 503 failure handling: PASSED")

        else:

            raise AssertionError(
                "Unmoderated message was accepted"
            )

        mock_broadcast.assert_not_called()

        print("Unmoderated broadcast prevention: PASSED")

    print("\nAI FAILURE HANDLING TEST PASSED")


async def run():

    from app.db.session import engine

    try:
        await main()
    finally:
        await engine.dispose()


if __name__ == "__main__":

    asyncio.run(
        run(),
        loop_factory=asyncio.SelectorEventLoop,
    )