
import asyncio
import sys

import uvicorn


async def main():
    config = uvicorn.Config(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        log_level="info",
    )

    server = uvicorn.Server(config)
    await server.serve()


if __name__ == "__main__":
    try:
        if sys.platform == "win32":
            asyncio.run(
                main(),
                loop_factory=asyncio.SelectorEventLoop,
            )
        else:
            asyncio.run(main())

    except KeyboardInterrupt:
        print("\nKrikbuzz Live server stopped successfully.")
