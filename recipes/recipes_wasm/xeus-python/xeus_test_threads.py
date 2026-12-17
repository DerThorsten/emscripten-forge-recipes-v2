# Python threads inside the kernel (threaded flavor only).
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

pytestmark = pytest.mark.skipif(
    not getattr(sys._emscripten_info, "pthreads", False),
    reason="kernel built without threads",
)


def test_thread_runs_in_another_thread():
    seen = []
    t = threading.Thread(target=lambda: seen.append(threading.get_ident()))
    t.start()
    t.join()
    assert seen and seen[0] != threading.get_ident()


def test_thread_pool():
    with ThreadPoolExecutor(max_workers=4) as pool:
        assert list(pool.map(lambda x: x * x, range(100))) == [x * x for x in range(100)]


def test_threads_share_a_lock():
    lock = threading.Lock()
    total = [0]

    def work():
        for _ in range(1000):
            with lock:
                total[0] += 1

    threads = [threading.Thread(target=work) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert total[0] == 4000


def test_sleep_in_a_thread():
    start = time.monotonic()
    t = threading.Thread(target=time.sleep, args=(0.2,))
    t.start()
    t.join()
    assert time.monotonic() - start >= 0.2


def test_many_threads_that_are_never_joined():
    # more than the worker pool holds: their workers must come back
    done = threading.Semaphore(0)
    for _ in range(40):
        threading.Thread(target=done.release).start()
        assert done.acquire(timeout=10)


def test_asyncio_run_in_a_thread():
    import asyncio

    async def main():
        await asyncio.sleep(0.01)
        return 42

    result = []
    t = threading.Thread(target=lambda: result.append(asyncio.run(main())))
    t.start()
    t.join()
    assert result == [42]
