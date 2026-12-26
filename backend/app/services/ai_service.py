import asyncio
import logging
import time

from functools import lru_cache
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from groq import AsyncGroq, APIError, RateLimitError

from app.core.config import settings

from app.core.ai_quota import (
    reserve_ai_request,
    set_model_cooldown,
    AIQuotaError,
)


logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    pass


# =====================================================
# MODEL CIRCUIT BREAKER
# =====================================================

_model_cooldowns: dict[str, float] = {}


def get_retry_after(exc: RateLimitError) -> float:

    headers = exc.response.headers

    retry_after = headers.get("retry-after")

    if retry_after:

        try:
            return max(1.0, float(retry_after))

        except ValueError:

            try:
                retry_time = parsedate_to_datetime(
                    retry_after
                )

                if retry_time.tzinfo is None:
                    retry_time = retry_time.replace(
                        tzinfo=timezone.utc
                    )

                return max(
                    1.0,
                    (
                        retry_time
                        - datetime.now(timezone.utc)
                    ).total_seconds(),
                )

            except (ValueError, TypeError, OverflowError):
                pass

    return settings.AI_RATE_LIMIT_COOLDOWN_SECONDS


def check_model_availability(model: str):

    blocked_until = _model_cooldowns.get(model, 0)

    remaining = blocked_until - time.monotonic()

    if remaining > 0:

        raise AIServiceError(
            f"AI model temporarily rate limited. "
            f"Retry after {remaining:.0f} seconds."
        )

    _model_cooldowns.pop(model, None)


# =====================================================
# GROQ CLIENT
# =====================================================

@lru_cache
def get_ai_client() -> AsyncGroq:

    if not settings.GROQ_API_KEY:

        raise AIServiceError(
            "Groq API key is not configured"
        )

    return AsyncGroq(
        api_key=settings.GROQ_API_KEY,
        timeout=settings.AI_TIMEOUT_SECONDS,
        max_retries=settings.AI_MAX_RETRIES,
    )


# =====================================================
# MULTI-MODEL AI GATEWAY
# =====================================================

async def generate_text(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
    max_tokens: int = 256,
    json_mode: bool = False,
    model: str | None = None,
    feature: str | None = None,
) -> str:

    selected_model = model or settings.GROQ_MODEL

    check_model_availability(selected_model)

    client = get_ai_client()

    # -------------------------------------------------
    # RESERVE AI REQUEST QUOTA
    # -------------------------------------------------

    try:

        await reserve_ai_request(selected_model)

    except AIQuotaError as exc:

        raise AIServiceError(str(exc)) from exc

    # -------------------------------------------------
    # REQUEST OPTIONS
    # -------------------------------------------------

    options = {}

    if json_mode:

        options["response_format"] = {
            "type": "json_object"
        }

    started_at = time.monotonic()

    try:

        async with asyncio.timeout(
            settings.AI_TIMEOUT_SECONDS
        ):

            response = await client.chat.completions.create(
                model=selected_model,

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

            raise AIServiceError(
                "Empty AI response"
            )

        content = response.choices[0].message.content

        if not content or not content.strip():

            raise AIServiceError(
                "Empty AI content"
            )

        elapsed = time.monotonic() - started_at

        logger.info(
            "AI request completed | Model: %s | "
            "Latency: %.2fs",
            selected_model,
            elapsed,
        )

        return content.strip()

    # -------------------------------------------------
    # RATE LIMIT HANDLING
    # -------------------------------------------------

    except RateLimitError as exc:

        cooldown = get_retry_after(exc)

        _model_cooldowns[selected_model] = (
            time.monotonic() + cooldown
        )

        await set_model_cooldown(
            selected_model,
            cooldown,
        )

        logger.warning(
            "AI rate limit reached | Model: %s | "
            "Cooldown: %.0fs",
            selected_model,
            cooldown,
        )

        raise AIServiceError(
            "AI model rate limit reached"
        ) from exc

    # -------------------------------------------------
    # GENERAL API FAILURE
    # -------------------------------------------------

    except (APIError, TimeoutError) as exc:

        logger.warning(
            "AI request failed | Model: %s | Error: %s",
            selected_model,
            type(exc).__name__,
        )

        raise AIServiceError(
            "AI service temporarily unavailable"
        ) from exc


# =====================================================
# CLIENT CLEANUP
# =====================================================

async def close_ai_client():

    if get_ai_client.cache_info().currsize:

        client = get_ai_client()

        try:
            await client.close()

        finally:
            get_ai_client.cache_clear()

    _model_cooldowns.clear()