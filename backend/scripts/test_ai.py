import asyncio
import time

from app.core.config import settings
from app.services.ai_service import (
    generate_text,
    get_ai_client,
    close_ai_client,
)


async def main():

    try:

        print("Testing Groq AI connectivity...")
        print("Model:", settings.GROQ_MODEL)

        client = get_ai_client()

        models = await client.models.list()

        available_models = {
            model.id for model in models.data
        }

        assert settings.GROQ_MODEL in available_models, (
            "Configured model is unavailable. "
            f"Available models: {sorted(available_models)}"
        )

        print("Model availability: PASSED")

        started_at = time.perf_counter()

        response = await generate_text(
            system_prompt=(
                "You are a cricket assistant. "
                "Respond with exactly the word READY."
            ),
            user_prompt="Connection test",
            temperature=0.0,
            max_tokens=256,
        )

        elapsed = time.perf_counter() - started_at

        print("AI Response:", response)
        print(f"Response time: {elapsed:.3f}s")

        assert response.strip().upper() == "READY"

        print("\nAI CONNECTIVITY TEST PASSED")

    finally:

        await close_ai_client()


if __name__ == "__main__":
    asyncio.run(main())