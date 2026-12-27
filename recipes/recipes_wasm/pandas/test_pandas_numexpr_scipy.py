"""pandas with numexpr installed, and scipy.fft, in one runtime: two libraries
that keep threads have to share the pool."""
import ctypes
import sys

import numpy as np
import pytest

A = np.arange(1e6)


def numexpr_threads(thread_pool):
    """numexpr starts a thread per core when it is imported (pandas imports
    it) and keeps them"""
    return thread_pool.cores


def fft_threads(thread_pool):
    """scipy.fft makes a pool of cores - 1 threads at the first transform, of
    the threads that are left, and keeps it"""
    return min(thread_pool.cores - 1, thread_pool.size - numexpr_threads(thread_pool))


def numexpr_parallel_elements():
    """The size of the last calculation numexpr's threads did (its global
    `th_params`: start, vlen, ...; only the parallel path writes it)"""
    import numexpr

    library = ctypes.CDLL(numexpr.interpreter.__file__)
    return (ctypes.c_ssize_t * 2).in_dll(library, "th_params")[1]


def compute():
    import pandas as pd
    import scipy.fft

    frame = pd.DataFrame({"a": A, "b": A})
    # both go through numexpr: eval, and arithmetic on a large frame
    np.testing.assert_array_equal(frame.eval("3*a + 4*b"), 7 * A)
    np.testing.assert_array_equal((frame + frame)["a"], 2 * A)
    image = A[:262144].reshape(64, 4096)
    np.testing.assert_allclose(scipy.fft.fft(image, axis=1, workers=-1), np.fft.fft(image, axis=1))
    spectrum = scipy.fft.rfft(frame["a"].to_numpy()[:4096])
    np.testing.assert_allclose(scipy.fft.irfft(spectrum), A[:4096], atol=1e-6)


# The first import is not done in a Python thread here, as in other recipes:
# pandas imports numexpr, numexpr starts its threads, and the libraries
# pandas loads after that are loaded forever in a thread that is not the main
# one (KNOWN_ISSUES.md: a library loaded in a thread while other threads
# exist).
@pytest.mark.threads
def test_import_starts_the_threads_of_numexpr(thread_pool):
    assert "pandas" not in sys.modules and "numexpr" not in sys.modules
    import numexpr
    import pandas  # noqa: F401
    from pandas.core.computation.check import NUMEXPR_INSTALLED

    assert NUMEXPR_INSTALLED
    assert numexpr.get_num_threads() == thread_pool.cores
    assert thread_pool.free() == thread_pool.size - numexpr_threads(thread_pool)


@pytest.mark.threads
def test_pandas_numexpr_and_scipy_fft_share_the_pool(thread_pool):
    compute()
    # numexpr's threads did the arithmetic of pandas: the last such
    # calculation was frame + frame, both columns in one block
    assert numexpr_parallel_elements() == 2 * A.size
    kept = numexpr_threads(thread_pool) + fft_threads(thread_pool)
    assert thread_pool.free() == thread_pool.size - kept
    compute()
    assert thread_pool.free() == thread_pool.size - kept


@pytest.mark.threads
def test_a_python_thread_next_to_them(thread_pool):
    import threading

    # one thread is left with as many cores as half the pool; with more
    # cores numexpr and scipy.fft have every thread, and Python says so.
    # (Everything is loaded by now: the thread loads no library.)
    kept = numexpr_threads(thread_pool) + fft_threads(thread_pool)
    errors = []

    def work():
        try:
            compute()
        except BaseException as error:
            errors.append(error)

    thread = threading.Thread(target=work)
    if kept == thread_pool.size:
        with pytest.raises(RuntimeError, match="can't start new thread"):
            thread.start()
    else:
        thread.start()
        thread.join()
        assert errors == []
    assert thread_pool.free() == thread_pool.size - kept
    compute()


def test_without_threads_too():
    compute()
