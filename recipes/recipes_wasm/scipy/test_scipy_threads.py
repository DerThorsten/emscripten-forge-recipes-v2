import io
import os
import sys
import threading

import numpy as np
import pytest
from numpy.testing import assert_allclose

# The ABI flavor of the runtime and of scipy: with or without threads.
THREADS = sys._emscripten_info.pthreads
TIMEOUT = 120  # seconds; a deadlock fails a test instead of hanging

# scipy.fft (ducc) sizes its thread pool by the cores the runtime reports. A
# kernel with its 4 threads reports 2; the runtime of pytester has 16 threads
# and reports more, so the test says 2 the way a user or a site would. (Read
# by ducc at the first transform.)
os.environ["DUCC0_NUM_THREADS"] = "2"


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
# runtime of this test has 16. All but 4 are kept busy, so that the tests run
# as code in a notebook does. (In scipy 1.18.1 build 0 every scipy.fft call
# raised "thread constructor failed" there, and HiGHS kept 4 threads.)
BUSY = park(free_threads() - 4)
FREE = 4 if THREADS else 0
# scipy.fft keeps cores - 1 threads from its first transform on: one here
FFT = 1 if THREADS else 0

import scipy.fft  # noqa: E402
import scipy.io  # noqa: E402
import scipy.signal  # noqa: E402
import scipy.sparse  # noqa: E402
from scipy.optimize import Bounds, LinearConstraint, linprog, milp  # noqa: E402

RNG = np.random.default_rng(0)
SIGNAL = RNG.random(4096)
IMAGE = RNG.random((64, 512))


def teardown_module():
    unpark(*BUSY)


def run_in_threads(function, count):
    results = [None] * count

    def work(i):
        results[i] = function(i)

    threads = [threading.Thread(target=work, args=(i,), daemon=True) for i in range(count)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(TIMEOUT)
    assert not any(thread.is_alive() for thread in threads), "deadlock"
    return results


def dct2(x):
    # DCT-II as scipy defines it, written out
    n = len(x)
    k = np.arange(n)
    return 2 * np.cos(np.pi * np.outer(k, 2 * k + 1) / (2 * n)) @ x


def check_fft(**workers):
    assert_allclose(scipy.fft.fft(SIGNAL, **workers), np.fft.fft(SIGNAL))
    assert_allclose(scipy.fft.rfft(SIGNAL, **workers), np.fft.rfft(SIGNAL))
    # many transforms in one call: what scipy.fft splits over its workers
    assert_allclose(scipy.fft.fft(IMAGE, axis=1, **workers), np.fft.fft(IMAGE, axis=1))
    assert_allclose(scipy.fft.fft2(IMAGE, **workers), np.fft.fft2(IMAGE))
    assert_allclose(scipy.fft.dct(SIGNAL[:256], **workers), dct2(SIGNAL[:256]))
    assert_allclose(scipy.fft.idct(scipy.fft.dct(IMAGE, **workers), **workers), IMAGE)


def test_fft_pool():
    assert free_threads() == FREE
    check_fft()
    # the pool of ducc is made at the first transform, also for one worker
    assert free_threads() == FREE - FFT


@pytest.mark.parametrize("workers", [None, 1, 2, 8, -1])
def test_fft(workers):
    check_fft(**({} if workers is None else {"workers": workers}))
    # more workers than the pool has is not an error; the pool does not grow
    assert free_threads() == FREE - FFT


def test_fft_two_workers_large():
    # enough rows for ducc to give half of them to its thread
    image = RNG.random((512, 2048))
    assert_allclose(scipy.fft.fft(image, axis=1, workers=2), np.fft.fft(image, axis=1))
    assert_allclose(scipy.fft.fft2(image, workers=2), np.fft.fft2(image))
    assert free_threads() == FREE - FFT


def test_fft_set_workers():
    with scipy.fft.set_workers(8):
        check_fft()
    assert free_threads() == FREE - FFT


def test_fftconvolve():
    a, b = SIGNAL[:1000], SIGNAL[1000:1300]
    assert_allclose(scipy.signal.fftconvolve(a, b), np.convolve(a, b))
    assert free_threads() == FREE - FFT


def solve_lp(i=0):
    # maximize x + 2y with x + y <= 4 + i, x <= 3, y <= 2
    result = linprog([-1, -2], A_ub=[[1, 1]], b_ub=[4 + i], bounds=[(0, 3), (0, 2)], method="highs")
    assert result.status == 0, result.message
    return result.x


def solve_mip():
    # maximize x + 2y with 2x + 2y <= 7 and integers from 0 to 3: (0, 3)
    result = milp(
        [-1, -2],
        constraints=LinearConstraint([[2, 2]], ub=[7]),
        integrality=[1, 1],
        bounds=Bounds(0, 3),
    )
    assert result.status == 0, result.message
    return result


def test_highs_keeps_no_thread():
    assert_allclose(solve_lp(), [2, 2])
    assert free_threads() == FREE - FFT
    result = solve_mip()
    assert_allclose(result.fun, -6)
    assert_allclose(result.x, [0, 3])
    assert free_threads() == FREE - FFT


def test_mmwrite_mmread():
    matrix = scipy.sparse.random_array((50, 40), density=0.2, rng=RNG, format="coo")
    target = io.BytesIO()
    scipy.io.mmwrite(target, matrix)
    target.seek(0)
    assert_allclose(scipy.io.mmread(target, spmatrix=False).toarray(), matrix.toarray())
    dense = RNG.random((30, 20))
    target = io.BytesIO()
    scipy.io.mmwrite(target, dense)
    target.seek(0)
    assert_allclose(scipy.io.mmread(target), dense)
    assert free_threads() == FREE - FFT


def test_python_threads_after_all_that():
    if not THREADS:
        with pytest.raises(RuntimeError, match="can't start new thread"):
            threading.Thread(target=print).start()
        return
    # 3 of the 4 threads of a kernel are still there (scipy.fft has one);
    # each computes transforms of its own sizes (scipy.fft shares its plans
    # and its thread between them) and solves a linear program
    def work(i):
        for n in range(100 + i, 400, 4):
            x = SIGNAL[:n]
            assert_allclose(scipy.fft.fft(x, workers=2), np.fft.fft(x))
        assert_allclose(scipy.fft.fft(IMAGE, axis=1, workers=2), np.fft.fft(IMAGE, axis=1))
        return solve_lp(i)

    for _ in range(2):
        results = run_in_threads(work, 3)
        assert_allclose(results, [[2, 2], [3, 2], [3, 2]])
    assert free_threads() == FREE - FFT
