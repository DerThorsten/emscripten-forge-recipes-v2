import os
import sys
import threading

import numpy as np
import pytest

# The ABI flavor of the runtime and of numexpr: with or without threads.
THREADS = sys._emscripten_info.pthreads

# numexpr takes the number of cores the runtime reports. A kernel with its 4
# threads reports 2; the runtime of pytester has 16 threads and reports more,
# so the test says 2 the way a user or a site would.
if THREADS:
    os.environ["NUMEXPR_NUM_THREADS"] = "2"  # read when numexpr is imported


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


# A kernel in the browser has the default pthread pool of pyjs, 4 threads; the
# runtime of this test has 16. All but 4 are kept busy from before the import
# of numexpr on, so that the tests run as code in a notebook does. (numexpr
# 2.14.2 build 0 started one thread per core at import and ended the process
# when the pool had fewer.)
POOL = free_threads()
BUSY = park(POOL - 4)
FREE = 4 if THREADS else 0
USED = 2 if THREADS else 0  # numexpr's threads; with 1 it has none

import numexpr  # noqa: E402

A = np.arange(1e6)


def teardown_module():
    unpark(*BUSY)


def evaluate():
    result = numexpr.evaluate("3*a + 4*b", {"a": A, "b": A})
    np.testing.assert_array_equal(result, 7 * A)


def test_threads_at_import():
    assert numexpr.get_num_threads() == (2 if THREADS else 1)
    evaluate()
    assert free_threads() == FREE - USED


def test_cores_are_those_of_the_runtime():
    assert numexpr.detect_number_of_cores() == os.cpu_count()
    assert numexpr.MAX_THREADS == 64  # upstream's, no number of ours


def test_more_than_the_maximum():
    before = numexpr.get_num_threads()
    with pytest.raises(ValueError, match="NUMEXPR_MAX_THREADS"):
        numexpr.set_num_threads(65)
    assert numexpr.get_num_threads() == before
    evaluate()


def test_more_than_free():
    # 8 threads with 4 in the runtime (no threads flavor: 2 with none): an
    # error, numexpr gives back what it started and goes on with one thread
    count = 8 if THREADS else 2
    with pytest.raises(RuntimeError, match=f"could not start {count} threads"):
        numexpr.set_num_threads(count)
    assert numexpr.get_num_threads() == 1
    evaluate()
    assert free_threads() == FREE


def test_no_thread_left():
    if not THREADS:
        return
    # one thread is free, numexpr wants two: it gives the one back
    others = park(3)
    try:
        with pytest.raises(RuntimeError, match="could not start 2 threads"):
            numexpr.set_num_threads(2)
        assert numexpr.get_num_threads() == 1
        evaluate()
        assert free_threads() == 1
    finally:
        unpark(*others)
    assert free_threads() == 4


def test_default_is_the_number_of_cores(monkeypatch):
    """What the import does without NUMEXPR_NUM_THREADS."""
    global BUSY
    cores = os.cpu_count()
    if THREADS:
        # more threads than are free: the import goes on with one thread
        monkeypatch.setenv("NUMEXPR_NUM_THREADS", "8")
        assert numexpr.utils._init_num_threads() == 1
        assert numexpr.get_num_threads() == 1
    monkeypatch.delenv("NUMEXPR_NUM_THREADS", raising=False)
    if THREADS:
        # with the whole pool of the runtime, as at a real start: the cores
        # are half of the pool, or fewer on a machine with fewer
        unpark(*BUSY)
        try:
            assert numexpr.utils._init_num_threads() == cores
            assert numexpr.get_num_threads() == cores
            evaluate()
            assert free_threads() == POOL - cores
        finally:
            numexpr.set_num_threads(1)
            BUSY = park(POOL - 4)
    else:
        assert numexpr.utils._init_num_threads() == 1
    assert free_threads() == FREE


def test_pandas_with_numexpr():
    import pandas as pd
    from pandas.core.computation.check import NUMEXPR_INSTALLED

    assert NUMEXPR_INSTALLED
    if THREADS:
        numexpr.set_num_threads(2)
    frame = pd.DataFrame({"a": A, "b": A})
    # both go through numexpr: eval, and arithmetic on a large frame
    np.testing.assert_array_equal(frame.eval("3*a + 4*b"), 7 * A)
    np.testing.assert_array_equal((frame + frame)["a"], 2 * A)
    assert free_threads() == FREE - USED
