"""scipy when the runtime has no thread left. A runtime of its own: scipy.fft
makes its pool once, at the first transform, and the scheduler of HiGHS
cannot be given back."""
import threading

import numpy as np
import pytest
from numpy.testing import assert_allclose

IMAGE = np.random.default_rng(0).random((64, 512))


def check_fft(**workers):
    import scipy.fft

    assert_allclose(scipy.fft.fft(IMAGE, axis=1, **workers), np.fft.fft(IMAGE, axis=1))
    assert_allclose(scipy.fft.fft2(IMAGE, **workers), np.fft.fft2(IMAGE))
    assert_allclose(scipy.fft.irfft(scipy.fft.rfft(IMAGE, **workers), **workers), IMAGE)


@pytest.mark.threads
def test_fft_without_a_thread(thread_pool):
    # every thread of the runtime is busy at the first transform: the pool of
    # ducc gets none (each call raised "thread constructor failed")
    stop = threading.Event()
    busy = [threading.Thread(target=stop.wait) for _ in range(thread_pool.size)]
    for thread in busy:
        thread.start()
    try:
        check_fft()
        check_fft(workers=2)
        check_fft(workers=-1)
    finally:
        stop.set()
        for thread in busy:
            thread.join()
    # the pool is made once: still no thread, and still right
    check_fft(workers=2)
    assert thread_pool.free() == thread_pool.size


@pytest.mark.threads
def test_highs_more_threads_than_free(thread_pool):
    from scipy.optimize import linprog

    def solve(**options):
        return linprog([-1, -2], A_ub=[[1, 1]], b_ub=[4], bounds=[(0, 3), (0, 2)], method="highs", options=options)

    # (ended the program) the scheduler takes the threads there are. HiGHS
    # does not solve with another number than asked for, and says so
    result = solve(threads=thread_pool.size + 2)
    assert result.status == 4, result.message
    assert thread_pool.free() == 0
    # the scheduler stays as it is (scipy has no way to reset it): its own
    # number of threads is solved with, another one is not
    assert_allclose(solve().x, [2, 2])
    assert solve(threads=2).status == 4
