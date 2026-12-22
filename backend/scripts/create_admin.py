import asyncio
import sys

from sqlalchemy import select

from app.db.session import AsyncSessionLocal, engine
from app.models.user import User


async def main():
    try:
        email = input("Enter admin email: ").strip().lower()

        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(User).where(User.email == email)
            )

            user = result.scalar_one_or_none()

            if user is None:
                print("User not found.")
                return

            user.role = "admin"

            await db.commit()

            print("Admin role assigned successfully.")
            print(f"Email: {user.email}")
            print(f"Role: {user.role}")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.run(
            main(),
            loop_factory=asyncio.SelectorEventLoop
        )
    else:
        asyncio.run(main())