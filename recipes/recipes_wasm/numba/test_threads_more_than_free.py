"""numba asked for more threads (NUMBA_NUM_THREADS) than the runtime has.
A runtime of its own: numba starts its threads once."""
import os
import threading
import warnings

import numpy as np
import pytest

ASKED = 64
os.environ["NUMBA_NUM_THREADS"] = str(ASKED)  # read when numba is imported

VALUES = np.arange(100000.0)


@pytest.fixture
def functions():
    import numba
    from numba import njit, prange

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

    return sum_squares, thread_ids


@pytest.mark.threads
def test_no_thread_left(thread_pool, functions):
    from numba import config

    assert config.NUMBA_NUM_THREADS == ASKED
    sum_squares, thread_ids = functions
    # Python has every thread
    stop = threading.Event()
    threads = [threading.Thread(target=stop.wait) for _ in range(thread_pool.size)]
    for thread in threads:
        thread.start()
    try:
        # an error, not a wait forever
        with pytest.raises(RuntimeError, match="the runtime has no thread left"):
            sum_squares(VALUES)
    finally:
        stop.set()
        for thread in threads:
            thread.join()
    assert thread_pool.free() == thread_pool.size


@pytest.mark.threads
def test_more_threads_than_free(thread_pool, functions):
    import numba

    sum_squares, thread_ids = functions
    size = thread_pool.size
    # (waited forever: work was given to threads that did not exist)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        np.testing.assert_allclose(sum_squares(VALUES), np.sum(VALUES * VALUES))
    assert any(f"in {size} threads, not in {ASKED}" in str(warning.message) for warning in caught), caught
    assert numba.get_num_threads() == size
    assert len(set(thread_ids(100000))) == size
    # numba has all threads, as asked for: Python says so, nothing waits forever
    assert thread_pool.free() == 0
    with pytest.raises(RuntimeError, match="can't start new thread"):
        threading.Thread(target=print).start()
    # more than there are: as many as there are
    numba.set_num_threads(ASKED)
    assert numba.get_num_threads() == size
    np.testing.assert_allclose(sum_squares(VALUES), np.sum(VALUES * VALUES))
    numba.set_num_threads(2)
    assert len(set(thread_ids(100000))) == 2
