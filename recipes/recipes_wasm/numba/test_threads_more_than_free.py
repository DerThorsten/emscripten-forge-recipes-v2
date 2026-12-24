"""numba asked for more threads (NUMBA_NUM_THREADS) than the runtime has
left: 4, as a kernel in the browser."""
import os
import sys
import threading
import warnings

import numpy as np
import pytest

# a Python with threads (the pthreads flavor)
THREADS = bool(getattr(sys._emscripten_info, "pthreads", False))
pytestmark = pytest.mark.skipif(not THREADS, reason="no threads in this flavor")
POOL = 16  # threads of the runtime of pytester

os.environ["NUMBA_NUM_THREADS"] = "8"  # read when numba is imported


def park(count):
    """Starts threads that only wait. Not more than the runtime has: its
    pthread pool is fixed, one thread more fails."""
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


# see test_threads.py
BUSY = park(POOL - 4) if THREADS else None


def test_8_threads_asked_for():
    import numba
    from numba import config, njit, prange

    assert len(BUSY[1]) == POOL - 4
    assert config.NUMBA_NUM_THREADS == 8

    @njit(parallel=True)
    def sum_squares(values):
        total = 0.0
        for i in prange(values.size):
            total += values[i] * values[i]
        return total

    @njit(parallel=True)
    def thread_ids(n):
        ids = np.zeros(n, dtype=np.int64)
        for i in prange(n):
            ids[i] = numba.get_thread_id()
        return ids

    values = np.arange(100000.0)
    # (waited forever: work was given to 8 threads, 4 of them did not exist)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        np.testing.assert_allclose(sum_squares(values), np.sum(values * values))
    assert any("in 4 threads, not in 8" in str(warning.message) for warning in caught), caught
    assert numba.get_num_threads() == 4
    assert len(set(thread_ids(100000))) == 4
    # more than there are: as many as there are
    numba.set_num_threads(8)
    assert numba.get_num_threads() == 4
    np.testing.assert_allclose(sum_squares(values), np.sum(values * values))
    numba.set_num_threads(2)
    assert len(set(thread_ids(100000))) == 2


def test_no_thread_left():
    # numba has all threads, as asked for: Python says so, nothing waits forever
    with pytest.raises(RuntimeError, match="can't start new thread"):
        threading.Thread(target=print).start()
    unpark(*BUSY)
