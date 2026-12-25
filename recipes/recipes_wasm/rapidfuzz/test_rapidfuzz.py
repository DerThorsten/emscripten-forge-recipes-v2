import sys
import threading

import numpy as np
import pytest

# a Python with threads (the pthreads flavor)
THREADS = bool(getattr(sys._emscripten_info, "pthreads", False))
POOL = 16  # threads of the runtime of pytester


def park(count):
    """Starts up to count threads that only wait; fewer when the runtime has
    no thread left."""
    stop = threading.Event()
    threads = []
    try:
        for _ in range(count):
            thread = threading.Thread(target=stop.wait)
            thread.start()
            threads.append(thread)
    except RuntimeError:
        pass
    return stop, threads


def unpark(stop, threads):
    stop.set()
    for thread in threads:
        thread.join()


# All but 4 threads are busy, as few free ones as a kernel in the browser has.
BUSY = park(POOL - 4) if THREADS else None

WORDS = [f"{i * 7919 % 10007:05d} item {i % 97} of the list" for i in range(1200)]


def test_ratio():
    from rapidfuzz import fuzz

    r = fuzz.ratio("this is a test", "this is a test!")
    assert 96.0 <= r <= 97.0


def test_compiled_extension():
    # without cmake the build falls back to the pure Python implementation
    import rapidfuzz.distance.metrics_cpp
    import rapidfuzz.fuzz_cpp
    import rapidfuzz.process_cpp_impl
    from rapidfuzz import fuzz

    assert fuzz.ratio.__module__ != "rapidfuzz.fuzz_py"


def test_extract():
    from rapidfuzz import process

    match, score, index = process.extractOne("00000 item 0 of the lisst", WORDS)
    assert (match, index) == (WORDS[0], 0)
    assert 90 < score < 100


def test_cdist_workers():
    """4.0.0 has a thread pool of its own. Asking for more workers than there
    are threads must give the same result, in both flavors."""
    from rapidfuzz import process

    serial = process.cdist(WORDS, WORDS, workers=1)
    assert serial.shape == (1200, 1200)
    assert np.all(np.diag(serial) == 100)

    if not THREADS:
        np.testing.assert_array_equal(process.cdist(WORDS, WORDS, workers=4), serial)
        np.testing.assert_array_equal(process.cdist(WORDS, WORDS, workers=-1), serial)
        return

    assert len(BUSY[1]) == POOL - 4
    # 2 workers: the calling thread and one thread of rapidfuzz' pool, which
    # it keeps. 3 of the 4 free threads are left.
    np.testing.assert_array_equal(process.cdist(WORDS, WORDS, workers=2), serial)
    rest = park(4)
    assert len(rest[1]) == 3

    # no thread is left: more workers get the one thread there is
    np.testing.assert_array_equal(process.cdist(WORDS, WORDS, workers=4), serial)
    np.testing.assert_array_equal(process.cdist(WORDS, WORDS, workers=-1), serial)

    unpark(*rest)
    unpark(*BUSY)
