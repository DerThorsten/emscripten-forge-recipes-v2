# All of pytest in a Python thread (a pthread): the first import of every
# module and every test. The main thread stays in its event loop, which a
# thread needs to start further threads.
import asyncio

from main import run_tests


async def main():
    await asyncio.to_thread(run_tests, in_thread=True)
