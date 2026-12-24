import sys
import threading

import numpy as np
import pytest

# The ABI flavor of the runtime and of numexpr: with or without threads.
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


# A kernel in the browser has the default pthread pool of pyjs, 4 threads; the
# runtime of this test has 16. All but 4 are kept busy from before the import
# of numexpr on, so that the tests run as code in a notebook does. (numexpr
# 2.14.2 build 0 started one thread per core at import and ended the process
# when the pool had fewer.)
BUSY = park(free_threads() - 4)
FREE = 4 if THREADS else 0

import numexpr  # noqa: E402

A = np.arange(1e6)


def teardown_module():
    unpark(*BUSY)


def evaluate():
    result = numexpr.evaluate("3*a + 4*b", {"a": A, "b": A})
    np.testing.assert_array_equal(result, 7 * A)


def test_default_is_one_thread():
    assert numexpr.get_num_threads() == 1
    assert numexpr.MAX_THREADS == 4
    evaluate()
    assert free_threads() == FREE


def test_two_threads():
    if THREADS:
        assert numexpr.set_num_threads(2) == 1
        assert numexpr.get_num_threads() == 2
        evaluate()
        assert free_threads() == 2
    else:
        with pytest.raises(RuntimeError, match="could not start 2 threads"):
            numexpr.set_num_threads(2)
        assert numexpr.get_num_threads() == 1
        evaluate()


def test_more_than_the_maximum():
    before = numexpr.get_num_threads()
    with pytest.raises(ValueError, match="NUMEXPR_MAX_THREADS"):
        numexpr.set_num_threads(8)
    assert numexpr.get_num_threads() == before
    evaluate()


def test_no_thread_left():
    numexpr.set_num_threads(1)
    assert free_threads() == FREE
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


def test_pandas_with_numexpr():
    import pandas as pd
    from pandas.core.computation.check import NUMEXPR_INSTALLED

    assert NUMEXPR_INSTALLED
    frame = pd.DataFrame({"a": A, "b": A})
    # both go through numexpr: eval, and arithmetic on a large frame
    np.testing.assert_array_equal(frame.eval("3*a + 4*b"), 7 * A)
    np.testing.assert_array_equal((frame + frame)["a"], 2 * A)
    assert free_threads() == FREE
