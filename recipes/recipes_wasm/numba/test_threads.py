"""numba's parallel mode with 4 free threads in the runtime, as a kernel in
the browser has, and with scipy installed."""
import os
import sys
import threading

import numpy as np
import pytest

# numba takes the number of cores the runtime reports. A kernel with its 4
# threads reports 2; the runtime of pytester has 16 threads and reports more,
# so the test says 2 the way a user or a site would.
os.environ["NUMBA_NUM_THREADS"] = "2"  # read when numba is imported

# a Python with threads (the pthreads flavor)
THREADS = bool(getattr(sys._emscripten_info, "pthreads", False))
pytestmark = pytest.mark.skipif(not THREADS, reason="no threads in this flavor")
POOL = 16  # threads of the runtime of pytester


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


# All but 4 threads are kept busy until the last test. The free ones are not
# counted first, as the tests of other recipes do: that starts and ends
# threads, and a thread that gets the web worker of an ended one cannot call
# into a library loaded later ("table index is out of bounds", a bug of the
# runtime). numba compiles, so loads libraries, all the time: with such a
# thread before it, its first parallel call waits forever.
BUSY = park(POOL - 4) if THREADS else None


def test_parallel_with_scipy_installed():
    import numba
    from numba import config, njit, prange

    assert len(BUSY[1]) == POOL - 4
    assert config.NUMBA_NUM_THREADS == 2
    assert "scipy.linalg" not in sys.modules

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
    # (waited forever: numba imports scipy.linalg while it compiles, and its
    # threads, started at the same time, could not load it)
    np.testing.assert_allclose(sum_squares(values), np.sum(values * values))
    assert "scipy.linalg" in sys.modules
    assert numba.threading_layer() == "workqueue"
    assert numba.get_num_threads() == 2
    assert len(set(thread_ids(100000))) == 2


def test_array_method_in_prange():
    # ("Cannot cast range_iter_int64 to range_iter_int32" on wasm32)
    from numba import njit, prange

    @njit(parallel=True)
    def row_means(matrix):
        out = np.zeros(matrix.shape[0])
        for i in prange(matrix.shape[0]):
            out[i] = matrix[i].mean()
        return out

    matrix = np.arange(20000.0).reshape(200, 100)
    np.testing.assert_allclose(row_means(matrix), matrix.mean(axis=1))


def test_set_num_threads():
    import numba
    from numba import njit, prange

    @njit(parallel=True)
    def count(n):
        total = 0
        for i in prange(n):
            total += 1
        return total

    with pytest.raises(ValueError, match="between 1 and 2"):
        numba.set_num_threads(8)
    numba.set_num_threads(1)
    assert count(100000) == 100000
    numba.set_num_threads(2)
    assert count(100000) == 100000


def test_python_thread_afterwards():
    from numba import njit, prange

    @njit(parallel=True)
    def count(n):
        total = 0
        for i in prange(n):
            total += 1
        return total

    # numba keeps 2 threads: 2 are left
    results = []
    threads = [threading.Thread(target=lambda: results.append(sum(range(1000)))) for _ in range(2)]
    for thread in threads:
        thread.start()
    with pytest.raises(RuntimeError, match="can't start new thread"):
        threading.Thread(target=print).start()
    for thread in threads:
        thread.join(120)
    assert results == [499500, 499500]
    # the threads of numba are still there
    assert count(100000) == 100000
    unpark(*BUSY)
