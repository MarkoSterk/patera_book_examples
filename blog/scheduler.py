"""Run one scheduler owner; web workers should set PATERA_ENABLE_JOBS=false."""
import asyncio
import os
import signal
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env", override=False)
os.environ["PATERA_ENABLE_JOBS"] = "true"

from asgi_lifespan import LifespanManager
from app import App


async def main():
    # LifespanManager runs the application's shutdown only when its block ends
    # normally, so Ctrl+C and SIGTERM set an event instead of raising.
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for number in (signal.SIGINT, signal.SIGTERM):
        signal.signal(number, lambda *_: loop.call_soon_threadsafe(stop.set))
    async with LifespanManager(App()):
        await stop.wait()


if __name__ == "__main__":
    asyncio.run(main())
