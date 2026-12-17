import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest
from numpy.testing import assert_allclose


def test_numpy():
    ones = np.ones(shape=[2, 3])
    assert ones.shape == (2, 3)


# threaded flavor only: numpy called from several python threads at once
threads = pytest.mark.skipif(
    not getattr(sys, "_emscripten_info", None) or not sys._emscripten_info.pthreads,
    reason="python without threads",
)


def _work(seed):
    """a mix of ufuncs, BLAS, LAPACK, sorting and random numbers"""
    rng = np.random.default_rng(seed)
    a = rng.standard_normal((120, 120))
    spd = a @ a.T + 120 * np.eye(120)
    return (
        np.sort(a, axis=None)[::97].sum()
        + np.linalg.cholesky(spd).trace()
        + np.linalg.solve(spd, a[0]).sum()
        + np.exp(-np.abs(a)).sum()
    )


@threads
def test_threads_same_results_as_serial():
    seeds = list(range(16))
    expected = [_work(seed) for seed in seeds]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for _ in range(3):
            assert_allclose(list(pool.map(_work, seeds)), expected)


@threads
def test_threads_really_run_in_other_threads():
    idents = set()

    def work(seed):
        idents.add(threading.get_ident())
        return _work(seed)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(work, range(16)))
    assert threading.get_ident() not in idents


@threads
def test_threads_write_to_one_array():
    out = np.zeros((4, 50_000))

    def fill(i):
        for _ in range(20):
            out[i] += np.arange(50_000) * (i + 1)

    workers = [threading.Thread(target=fill, args=(i,)) for i in range(4)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()
    assert_allclose(out, 20 * np.outer(np.arange(1, 5), np.arange(50_000)))


@threads
def test_threads_exception_reaches_the_caller():
    # (not a LinAlgError: numpy finds those with floating point status flags,
    # which wasm does not have; cholesky of a bad matrix returns nan there)
    def fail(_):
        return np.zeros(3) @ np.zeros(4)

    with ThreadPoolExecutor(max_workers=2) as pool:
        with pytest.raises(ValueError):
            list(pool.map(fail, range(2)))


def test_openblas_build_config():
    cfg = np.show_config(mode="dicts")
    blas = cfg["Build Dependencies"]["blas"]
    lapack = cfg["Build Dependencies"]["lapack"]
    if "openblas" not in blas.get("name", ""):
        pytest.skip("built with numpy's bundled BLAS / LAPACK (no openblas package yet)")
    assert blas["found"] is True
    assert lapack["found"] is True
    # scipy-openblas.pc alias is used to bypass Meson's OpenBLAS factory.
    assert "openblas" in blas["name"]
    assert "openblas configuration" in blas
    assert blas["openblas configuration"] != "unknown"


# Large enough that OpenBLAS blocked kernels are exercised (not tiny fallbacks).
N = 300


def test_blas_matmul():
    rng = np.random.default_rng(0)
    a = rng.standard_normal((N, N))
    b = rng.standard_normal((N, N))
    c = a @ b
    assert c.shape == (N, N)
    assert_allclose(c, np.dot(a, b))
    assert_allclose(c.T, b.T @ a.T)


def test_lapack_cholesky():
    rng = np.random.default_rng(1)
    x = rng.standard_normal((N, N))
    a = x @ x.T + N * np.eye(N)
    l = np.linalg.cholesky(a)
    assert_allclose(l @ l.T, a)


def test_lapack_solve():
    rng = np.random.default_rng(2)
    a = rng.standard_normal((N, N))
    b = rng.standard_normal(N)
    x = np.linalg.solve(a, b)
    assert_allclose(a @ x, b)


def test_lapack_eigh():
    rng = np.random.default_rng(3)
    x = rng.standard_normal((N, N))
    a = x @ x.T
    evals, evecs = np.linalg.eigh(a)
    assert evals.shape == (N,)
    assert evecs.shape == (N, N)
    assert_allclose(evecs.T @ evecs, np.eye(N), atol=1e-8)
    assert_allclose(evecs @ np.diag(evals) @ evecs.T, a)
