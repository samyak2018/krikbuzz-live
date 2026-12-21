import asyncio
import sys

from sqlalchemy import text

from app.db.session import engine


async def test_connection():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(
                text("SELECT current_database()")
            )

            print("Database connected successfully!")
            print("Database:", result.scalar())

    finally:
        await engine.dispose()


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.run(
            test_connection(),
            loop_factory=asyncio.SelectorEventLoop
        )
    else:
        asyncio.run(test_connection())