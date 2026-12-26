import logging

from uuid import uuid4

from app.core.redis_client import get_redis


logger = logging.getLogger(__name__)


class AIQuotaError(Exception):
    pass


# =====================================================
# MODEL AND FEATURE REQUEST BUDGETS
# =====================================================

MODEL_LIMITS = {
    "qwen/qwen3.8-27b": (9, 90),
    "openai/gpt-oss-120b": (9, 90),
    "openai/gpt-oss-20b": (9, 90),
    "openai/gpt-oss-safeguard-20b": (2, 90),
}

FEATURE_LIMITS = {
    "commentary": (2, 30),
}


# =====================================================
# ATOMIC MODEL + FEATURE QUOTA RESERVATION
# =====================================================

RESERVE_QUOTA_SCRIPT = """
local minute_key = KEYS[1]
local daily_key = KEYS[2]
local cooldown_key = KEYS[3]

local minute_limit = tonumber(ARGV[1])
local daily_limit = tonumber(ARGV[2])
local request_id = ARGV[3]

local feature_enabled = #KEYS == 5

local cooldown = redis.call('TTL', cooldown_key)

if cooldown >= 0 or cooldown == -1 then
    return {0, 'cooldown', cooldown}
end

local server_time = redis.call('TIME')

local now = tonumber(server_time[1])
    + tonumber(server_time[2]) / 1000000

local function count_requests(key, window)

    redis.call(
        'ZREMRANGEBYSCORE',
        key,
        '-inf',
        now - window
    )

    return redis.call('ZCARD', key)
end

-- Check model-level limits.

local minute_count = count_requests(
    minute_key, 60
)

local daily_count = count_requests(
    daily_key, 86400
)

if daily_count >= daily_limit then
    return {0, 'daily_limit', daily_count}
end

if minute_count >= minute_limit then
    return {0, 'minute_limit', minute_count}
end

-- Check feature-level limits.

if feature_enabled then

    local feature_minute_limit = tonumber(ARGV[4])
    local feature_daily_limit = tonumber(ARGV[5])

    local feature_minute_count = count_requests(
        KEYS[4], 60
    )

    local feature_daily_count = count_requests(
        KEYS[5], 86400
    )

    if feature_daily_count >= feature_daily_limit then
        return {
            0,
            'feature_daily_limit',
            feature_daily_count
        }
    end

    if feature_minute_count >= feature_minute_limit then
        return {
            0,
            'feature_minute_limit',
            feature_minute_count
        }
    end
end

-- Reserve quota only after all checks pass.

local function reserve(key, expiry)

    redis.call(
        'ZADD',
        key,
        now,
        request_id
    )

    redis.call(
        'EXPIRE',
        key,
        expiry
    )
end

reserve(minute_key, 120)
reserve(daily_key, 86500)

if feature_enabled then

    reserve(KEYS[4], 120)
    reserve(KEYS[5], 86500)

end

return {
    1,
    minute_count + 1,
    daily_count + 1
}
"""


# =====================================================
# MODEL REDIS KEY GENERATION
# =====================================================

def get_quota_keys(model: str):

    prefix = f"krikbuzz:ai:{{{model}}}"

    return (
        f"{prefix}:minute",
        f"{prefix}:daily",
        f"{prefix}:cooldown",
    )


# =====================================================
# FEATURE REDIS KEY GENERATION
# =====================================================

def get_feature_quota_keys(
    model: str,
    feature: str,
):

    prefix = (
        f"krikbuzz:ai:{{{model}}}:feature:{feature}"
    )

    return (
        f"{prefix}:minute",
        f"{prefix}:daily",
    )


# =====================================================
# RESERVE AI REQUEST
# =====================================================

async def reserve_ai_request(
    model: str,
    feature: str | None = None,
):

    limits = MODEL_LIMITS.get(model)

    if limits is None:

        raise AIQuotaError(
            f"No request budget configured for {model}"
        )

    client = get_redis()

    if client is None:

        raise AIQuotaError(
            "Shared AI quota manager unavailable"
        )

    minute_limit, daily_limit = limits

    keys = list(
        get_quota_keys(model)
    )

    args = [
        minute_limit,
        daily_limit,
        uuid4().hex,
    ]

    # Add feature-level quota keys and limits.

    if feature is not None:

        feature_limits = FEATURE_LIMITS.get(
            feature
        )

        if feature_limits is None:

            raise AIQuotaError(
                f"Unknown AI feature: {feature}"
            )

        keys.extend(
            get_feature_quota_keys(
                model,
                feature,
            )
        )

        args.extend(feature_limits)

    # Execute the complete reservation atomically.

    try:

        result = await client.eval(
            RESERVE_QUOTA_SCRIPT,
            len(keys),
            *keys,
            *args,
        )

    except Exception as exc:

        logger.warning(
            "AI quota reservation failed | Model: %s",
            model,
        )

        raise AIQuotaError(
            "AI quota manager temporarily unavailable"
        ) from exc

    # Handle quota rejection.

    if int(result[0]) != 1:

        reason = result[1]

        if isinstance(reason, bytes):

            reason = reason.decode("utf-8")

        raise AIQuotaError(
            f"AI request rejected: {reason}"
        )

    logger.info(
        "AI quota reserved | Model: %s | "
        "Feature: %s | Minute: %s/%s | Daily: %s/%s",
        model,
        feature or "general",
        result[1],
        minute_limit,
        result[2],
        daily_limit,
    )


# =====================================================
# DISTRIBUTED MODEL COOLDOWN
# =====================================================

COOLDOWN_SCRIPT = """
local current = redis.call('TTL', KEYS[1])
local requested = tonumber(ARGV[1])

if current ~= -1 and current < requested then

    redis.call(
        'SET',
        KEYS[1],
        'blocked',
        'EX',
        requested
    )

end

return 1
"""


async def set_model_cooldown(
    model: str,
    seconds: float,
):

    client = get_redis()

    if client is None:
        return

    _, _, cooldown_key = get_quota_keys(model)

    duration = max(
        1,
        int(seconds + 0.999),
    )

    try:

        await client.eval(
            COOLDOWN_SCRIPT,
            1,
            cooldown_key,
            duration,
        )

    except Exception:

        logger.warning(
            "Shared AI cooldown failed | Model: %s",
            model,
        )