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


def test_first_import_of_an_extension_module_in_a_thread():
    # The thread loads the library (python-cjkcodecs, which nothing has
    # imported yet); the main thread catches up while it waits in join, and
    # then uses the library itself.
    assert "_codecs_jp" not in sys.modules
    result = []
    t = threading.Thread(target=lambda: result.append("日本".encode("shift_jis")))
    t.start()
    t.join()
    assert len(result[0]) == 4
    assert result[0].decode("shift_jis") == "日本"


def test_ctypes_callbacks_and_numpy_loaded_first_by_main():
    # The callbacks are table slots that only the thread has. numpy's
    # libraries are loaded by the main thread first, then by the thread.
    # (Was "function signature mismatch", which ends the kernel.)
    import ctypes

    assert "numpy" not in sys.modules
    ready, go, results = threading.Event(), threading.Event(), []

    def work():
        callback_type = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int)
        callbacks = [callback_type(lambda x, i=i: x + i) for i in range(300)]
        ready.set()
        go.wait(60)
        import numpy.random

        results.append(float(numpy.random.default_rng(0).random()))
        results.append([callback(1) for callback in callbacks])

    t = threading.Thread(target=work)
    t.start()
    assert ready.wait(60)
    import numpy.random

    on_main = float(numpy.random.default_rng(0).random())
    go.set()
    t.join()
    assert results[0] == on_main
    assert results[1] == list(range(1, 301))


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
