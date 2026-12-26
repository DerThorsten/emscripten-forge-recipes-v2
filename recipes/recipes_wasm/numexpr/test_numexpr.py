import ctypes
import os

import numexpr
import numexpr.interpreter
import numpy as np
import pytest

A = np.arange(1e6)


def evaluate():
    result = numexpr.evaluate("3*a + 4*b", {"a": A, "b": A})
    np.testing.assert_array_equal(result, 7 * A)


def parallel_elements():
    """The size of the last calculation numexpr's threads did (its global
    `th_params`: start, vlen, ...; only the parallel path writes it)"""
    library = ctypes.CDLL(numexpr.interpreter.__file__)
    return (ctypes.c_ssize_t * 2).in_dll(library, "th_params")[1]


def test_evaluate():
    # one thread per core the runtime reports, started by the import
    assert numexpr.get_num_threads() == numexpr.detect_number_of_cores() == os.cpu_count()
    evaluate()


def test_more_than_the_maximum():
    before = numexpr.get_num_threads()
    with pytest.raises(ValueError, match="NUMEXPR_MAX_THREADS"):
        numexpr.set_num_threads(numexpr.MAX_THREADS + 1)
    assert numexpr.get_num_threads() == before
    evaluate()


def test_pandas():
    import pandas as pd
    from pandas.core.computation.check import NUMEXPR_INSTALLED

    assert NUMEXPR_INSTALLED
    frame = pd.DataFrame({"a": A, "b": A})
    # both go through numexpr: eval, and arithmetic on a large frame
    np.testing.assert_array_equal(frame.eval("3*a + 4*b"), 7 * A)
    np.testing.assert_array_equal((frame + frame)["a"], 2 * A)


@pytest.mark.no_threads
def test_no_second_thread():
    with pytest.raises(RuntimeError, match="could not start 2 threads"):
        numexpr.set_num_threads(2)
    assert numexpr.get_num_threads() == 1
    evaluate()


@pytest.mark.threads
def test_keeps_one_thread_per_core(thread_pool):
    evaluate()
    assert parallel_elements() == A.size
    assert thread_pool.free() == thread_pool.size - thread_pool.cores


@pytest.mark.threads
def test_more_threads_than_free(thread_pool, monkeypatch):
    # (build 0 ended the process) numexpr gives back what it started and goes
    # on with one thread, which is the caller's
    count = thread_pool.size + 1
    with pytest.raises(RuntimeError, match=f"could not start {count} threads"):
        numexpr.set_num_threads(count)
    assert numexpr.get_num_threads() == 1
    evaluate()
    assert thread_pool.free() == thread_pool.size
    # what the import does then: no error
    monkeypatch.setenv("NUMEXPR_NUM_THREADS", str(count))
    assert numexpr.utils._init_num_threads() == 1
    # and with enough threads again
    numexpr.set_num_threads(thread_pool.cores)
    evaluate()
    assert parallel_elements() == A.size
    assert thread_pool.free() == thread_pool.size - thread_pool.cores
