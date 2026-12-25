"""scipy.fft when the runtime has no thread left at the first transform."""
import sys
import threading

import numpy as np
from numpy.testing import assert_allclose

# The ABI flavor of the runtime and of scipy: with or without threads.
THREADS = sys._emscripten_info.pthreads


def park(limit):
    """Starts threads that only wait: as many as the runtime can still start
    (its pthread pool is fixed, one thread more fails), at most `limit`."""
    stop = threading.Event()
    threads = []
    try:
        for _ in range(limit):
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


def free_threads():
    """How many threads the runtime can still start. No threads flavor: 0."""
    parked = park(64)
    unpark(*parked)
    return len(parked[1])


import scipy.fft  # noqa: E402

RNG = np.random.default_rng(0)
IMAGE = RNG.random((64, 512))


def check_fft(**workers):
    assert_allclose(scipy.fft.fft(IMAGE, axis=1, **workers), np.fft.fft(IMAGE, axis=1))
    assert_allclose(scipy.fft.fft2(IMAGE, **workers), np.fft.fft2(IMAGE))
    assert_allclose(scipy.fft.irfft(scipy.fft.rfft(IMAGE, **workers), **workers), IMAGE)


def test_fft_without_a_thread():
    # every thread of the runtime is busy: the pool of ducc gets none
    # (each call raised "thread constructor failed")
    pool = free_threads()
    busy = park(pool)
    try:
        assert free_threads() == 0
        check_fft()
        check_fft(workers=2)
        check_fft(workers=-1)
    finally:
        unpark(*busy)
    # the pool is made once: still no thread, and still right
    check_fft(workers=2)
    assert free_threads() == pool
