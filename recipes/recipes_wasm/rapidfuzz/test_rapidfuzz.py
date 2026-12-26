import threading

import numpy as np
import pytest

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


# 4.0.0 has a thread pool of its own. Asking for more workers than there are
# threads must give the same result, in both flavors.


@pytest.mark.threads
def test_cdist_keeps_one_thread_for_two_workers(thread_pool):
    from rapidfuzz import process

    serial = process.cdist(WORDS, WORDS, workers=1)
    assert thread_pool.free() == thread_pool.size
    # 2 workers: the calling thread and one thread of rapidfuzz' pool, which
    # it keeps
    np.testing.assert_array_equal(process.cdist(WORDS, WORDS, workers=2), serial)
    assert thread_pool.free() == thread_pool.size - 1

    # no thread is left: more workers get the one thread there is
    stop = threading.Event()
    waiting = [threading.Thread(target=stop.wait) for _ in range(thread_pool.size - 1)]
    for thread in waiting:
        thread.start()
    np.testing.assert_array_equal(process.cdist(WORDS, WORDS, workers=4), serial)
    stop.set()
    for thread in waiting:
        thread.join()


def test_cdist_more_workers_than_threads():
    from rapidfuzz import process

    serial = process.cdist(WORDS, WORDS, workers=1)
    assert serial.shape == (1200, 1200)
    assert np.all(np.diag(serial) == 100)
    np.testing.assert_array_equal(process.cdist(WORDS, WORDS, workers=8), serial)
    np.testing.assert_array_equal(process.cdist(WORDS, WORDS, workers=-1), serial)
