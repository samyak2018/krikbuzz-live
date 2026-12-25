import logging

from urllib.parse import urlsplit, unquote

from redis.asyncio import Redis

from app.core.config import settings


logger = logging.getLogger("uvicorn.error")

redis_client: Redis | None = None


# =====================================================
# INITIALIZE REDIS
# =====================================================

async def initialize_redis() -> Redis | None:

    global redis_client

    if not settings.REDIS_ENABLED:

        logger.info("Redis disabled")

        return None

    if redis_client is not None:
        return redis_client

    url = urlsplit(settings.REDIS_URL)

    if url.scheme != "rediss" or not url.hostname:
        raise ValueError("Invalid secure Redis URL")

    client = Redis(
        host=url.hostname,
        port=url.port or 6379,
        username="default",
        password=unquote(url.password or ""),
        ssl=True,
        protocol=2,
        decode_responses=True,
        socket_connect_timeout=(
            settings.REDIS_TIMEOUT_SECONDS
        ),
        socket_timeout=(
            settings.REDIS_TIMEOUT_SECONDS
        ),
        health_check_interval=30,
        max_connections=20,
    )

    try:

        await client.ping()

    except Exception:

        await client.aclose()

        raise

    redis_client = client

    logger.info("Redis connection established")

    return redis_client


# =====================================================
# GET REDIS CLIENT
# =====================================================

def get_redis() -> Redis | None:

    return redis_client


# =====================================================
# CLOSE REDIS CONNECTION
# =====================================================

async def close_redis():

    global redis_client

    if redis_client is not None:

        try:

            await redis_client.aclose()

        finally:

            redis_client = None

        logger.info("Redis connection closed")