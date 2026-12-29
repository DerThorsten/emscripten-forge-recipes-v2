import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

# (numpy is not imported here: the first test imports it in a thread)


@pytest.fixture
def np():
    import numpy

    return numpy


def _work(np, seed):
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


def _known_results(np):
    a = np.arange(1_000_000, dtype=np.int64)
    assert a.sum() == 499_999_500_000
    assert np.sort(a[::-1])[123] == 123
    m = np.array([[2.0, 1.0], [1.0, 3.0]])
    np.testing.assert_allclose(np.linalg.solve(m, [3.0, 5.0]), [0.8, 1.4])
    np.testing.assert_allclose(np.linalg.det(m), 5.0)
    np.testing.assert_allclose(np.fft.ifft(np.fft.fft(a[:64])).real, a[:64], atol=1e-9)
    assert np.random.default_rng(0).integers(0, 10, 5).tolist() == [8, 6, 5, 2, 3]


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "numpy" not in sys.modules
    import numpy

    _known_results(numpy)


def test_numpy(np):
    ones = np.ones(shape=[2, 3])
    assert ones.shape == (2, 3)
    _known_results(np)


# threaded flavor only: numpy called from several python threads at once
@pytest.mark.threads
def test_threads_same_results_as_serial(np):
    seeds = list(range(16))
    expected = [_work(np, seed) for seed in seeds]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for _ in range(3):
            results = list(pool.map(lambda seed: _work(np, seed), seeds))
            np.testing.assert_allclose(results, expected)


@pytest.mark.threads
def test_threads_really_run_in_other_threads(np):
    idents = set()

    def work(seed):
        idents.add(threading.get_ident())
        return _work(np, seed)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(work, range(16)))
    assert threading.get_ident() not in idents


@pytest.mark.threads
def test_threads_write_to_one_array(np):
    out = np.zeros((4, 50_000))

    def fill(i):
        for _ in range(20):
            out[i] += np.arange(50_000) * (i + 1)

    workers = [threading.Thread(target=fill, args=(i,)) for i in range(4)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()
    np.testing.assert_allclose(out, 20 * np.outer(np.arange(1, 5), np.arange(50_000)))


@pytest.mark.threads
def test_threads_exception_reaches_the_caller(np):
    # (not a LinAlgError: numpy finds those with floating point status flags,
    # which wasm does not have; cholesky of a bad matrix returns nan there)
    def fail(_):
        return np.zeros(3) @ np.zeros(4)

    with ThreadPoolExecutor(max_workers=2) as pool:
        with pytest.raises(ValueError):
            list(pool.map(fail, range(2)))


@pytest.mark.threads
def test_keeps_no_thread(np, thread_pool):
    # numpy has no threads of its own: after linear algebra on large arrays
    # the whole pool is free
    a = np.random.default_rng(0).standard_normal((300, 300))
    np.linalg.solve(a @ a.T + 300 * np.eye(300), a[0])
    np.sort(a, axis=None)
    assert thread_pool.free() == thread_pool.size


def test_openblas_build_config(np):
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


def test_blas_matmul(np):
    rng = np.random.default_rng(0)
    a = rng.standard_normal((N, N))
    b = rng.standard_normal((N, N))
    c = a @ b
    assert c.shape == (N, N)
    np.testing.assert_allclose(c, np.dot(a, b))
    np.testing.assert_allclose(c.T, b.T @ a.T)


def test_lapack_cholesky(np):
    rng = np.random.default_rng(1)
    x = rng.standard_normal((N, N))
    a = x @ x.T + N * np.eye(N)
    l = np.linalg.cholesky(a)
    np.testing.assert_allclose(l @ l.T, a)


def test_lapack_solve(np):
    rng = np.random.default_rng(2)
    a = rng.standard_normal((N, N))
    b = rng.standard_normal(N)
    x = np.linalg.solve(a, b)
    np.testing.assert_allclose(a @ x, b)


def test_lapack_eigh(np):
    rng = np.random.default_rng(3)
    x = rng.standard_normal((N, N))
    a = x @ x.T
    evals, evecs = np.linalg.eigh(a)
    assert evals.shape == (N,)
    assert evecs.shape == (N, N)
    np.testing.assert_allclose(evecs.T @ evecs, np.eye(N), atol=1e-8)
    np.testing.assert_allclose(evecs @ np.diag(evals) @ evecs.T, a)
