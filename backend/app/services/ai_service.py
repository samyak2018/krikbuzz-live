import asyncio
import logging
from functools import lru_cache

from groq import AsyncGroq, APIError

from app.core.config import settings


logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    pass


@lru_cache
def get_ai_client() -> AsyncGroq:

    if not settings.GROQ_API_KEY:
        raise AIServiceError("Groq API key is not configured")

    return AsyncGroq(
        api_key=settings.GROQ_API_KEY,
        timeout=settings.AI_TIMEOUT_SECONDS,
        max_retries=settings.AI_MAX_RETRIES,
    )


async def generate_text(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
    max_tokens: int = 256,
    json_mode: bool = False,
) -> str:

    client = get_ai_client()

    options = {}

    if json_mode:
        options["response_format"] = {
            "type": "json_object"
        }

    try:

        async with asyncio.timeout(
            settings.AI_TIMEOUT_SECONDS
        ):

            response = await client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": user_prompt,
                    },
                ],
                temperature=temperature,
                max_completion_tokens=max_tokens,
                **options,
            )

        if not response.choices:
            raise AIServiceError("Empty AI response")

        content = response.choices[0].message.content

        if not content or not content.strip():
            raise AIServiceError("Empty AI content")

        return content.strip()

    except (APIError, TimeoutError) as exc:

        logger.warning(
            "AI request failed: %s",
            type(exc).__name__,
        )

        raise AIServiceError(
            "AI service temporarily unavailable"
        ) from exc


async def close_ai_client():

    if get_ai_client.cache_info().currsize:

        client = get_ai_client()

        try:
            await client.close()

        finally:
            get_ai_client.cache_clear()