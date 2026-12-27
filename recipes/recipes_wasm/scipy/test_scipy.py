import io
import sys
import threading
import time

import numpy as np
import pytest
from numpy.testing import assert_allclose

RNG = np.random.default_rng(0)
SIGNAL = RNG.random(4096)
IMAGE = RNG.random((64, 512))
LARGE = RNG.random((512, 8192))  # enough rows for every thread of scipy.fft


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "scipy" not in sys.modules
    import scipy.linalg
    import scipy.sparse.linalg
    import scipy.special

    a = RNG.random((200, 200)) + 200 * np.eye(200)
    b = RNG.random(200)
    assert_allclose(a @ scipy.linalg.solve(a, b), b)
    assert_allclose(a @ scipy.sparse.linalg.spsolve(scipy.sparse.csc_array(a), b), b)
    assert_allclose(scipy.special.jv(2.5, 2.0), 0.223924531)
    # OpenBLAS and SuperLU have no threads: only this one is taken
    assert thread_pool.free() == thread_pool.size - 1


def test_import():
    import scipy
    print("scipy.__version__:", scipy.__version__)


def _assert_openblas(pkg, cfg):
    # Meson CONFIG _cleanup() drops falsey values, so "found" is absent when
    # BLAS was not found and name is "auto". OpenBLAS builds record the name
    # as "openblas" or "scipy-openblas" (NumPy's pkg-config alias).
    deps = cfg["Build Dependencies"]
    for kind in ("blas", "lapack"):
        dep = deps.get(kind) or {}
        name = str(dep.get("name") or "").lower()
        assert "openblas" in name, f"{pkg} {kind} is not OpenBLAS: {dep!r}"
        if "found" in dep:
            assert dep["found"] is True, (pkg, kind, dep)
        obcfg = dep.get("openblas configuration")
        if obcfg is not None:
            assert obcfg != "unknown", (pkg, kind, dep)


def test_config():
    import scipy
    from packaging.version import Version
    c = scipy.show_config(mode="dicts")

    assert c["Compilers"]["c"]["name"] == "emscripten"
    assert c["Compilers"]["c"]["commands"] == "emcc"

    assert c["Compilers"]["c++"]["name"] == "emscripten"
    assert c["Compilers"]["c++"]["commands"] == "em++"

    assert c["Compilers"]["fortran"]["name"] == "llvm-flang"
    assert Version(c["Compilers"]["fortran"]["version"]).major >= 23


def test_openblas_build_config():
    import scipy

    # TODO: re-enable when numpy compiled using openblas
    #_assert_openblas("numpy", np.show_config(mode="dicts"))

    _assert_openblas("scipy", scipy.show_config(mode="dicts"))


def test_cholesky():
    from scipy.linalg import cholesky
    a = np.array([[1, -2j], [2j, 5]])
    L = cholesky(a, lower=True)
    assert_allclose(L, [[1.+0.j, 0.+0.j], [0.+2.j, 1.+0.j]])
    assert_allclose(L @ L.conj(), [[1, 0], [0, 1]])


def test_delaunay():
    from scipy.spatial import Delaunay
    points = np.array([[0, 0], [0, 1.1], [1, 0], [1, 1]])
    tri = Delaunay(points)
    assert_allclose(tri.simplices, [[2, 3, 0],[3, 1, 0]])
    assert_allclose(tri.neighbors, [[1, -1, -1], [-1, 0, -1]])


def test_differentiate():
    from scipy.differentiate import derivative
    f = np.exp
    df = np.exp  # true derivative
    x = np.linspace(1, 2, 5)
    res = derivative(f, x)
    # Approximation of the derivative
    assert_allclose(res.df, [2.718281828, 3.490342957, 4.48168907 , 5.754602676, 7.389056099])
    # Estimate of the error
    assert all(res.error < 2e-11)


def test_eigh():
    from scipy.linalg import eigh
    rng = np.random.default_rng(seed=42)
    x = rng.random((5, 5)) - 0.5
    x = np.dot(x, x.T)  # Symmetric matrix
    evals, evecs = eigh(x)
    assert_allclose(evals, [0.038501249, 0.207864672, 0.302143167, 0.591284592, 1.048814273])


def test_integrate():
    import scipy.integrate as integrate
    def integrand(x, a, b):
        return a*x**2 + b
    res = integrate.quad(integrand, 0, 1, args=(2, 1))
    assert_allclose(res, [1.666666667, 1.850371708e-14])


def test_interpolate():
    from scipy.interpolate import CubicSpline
    x = np.arange(10)
    y = np.sin(x)
    cs = CubicSpline(x, y)
    xs = np.arange(-0.3, 9.6, 1.0)
    assert_allclose(cs(xs), [-0.36576246, 0.65883730, 0.98512265, 0.42673135, -0.52968331, -0.99739603, -0.54927311, 0.40679813, 0.97823008, 0.68985652])
    assert_allclose(cs(xs, 1), [1.2900568, 0.71729263, -0.106572, -0.90408762, -0.85114626, -0.021004111, 0.83056275, 0.9153987, 0.16896908, -0.7710857])
    assert_allclose(cs(xs, 2), [-0.44721395, -0.69831441, -0.94941486, -0.40780254, 0.53088873, 0.9730695, 0.53212289, -0.43567411, -0.86394635, -1.0161632])
    assert_allclose(cs(xs, 3), [-0.25110045, -0.25110045, -0.25110045, 0.88134636, 0.96326767, 0.21885782, -0.72371994, -1.0724015, -0.15221686, -0.15221686])


def test_linalg():
    from scipy.linalg import inv
    Ainv = inv([[1,2],[3,4]])
    assert_allclose(Ainv, [[-2, 1], [1.5, -0.5]])


def test_schur():
    from scipy.linalg import schur
    for A in (
        np.array([[1.0, 2.0], [3.0, 4.0]]),
        np.array([[1.0, 2.0j], [3.0j, 4.0]]),
    ):
        T, Z = schur(A)
        assert_allclose(Z @ T @ Z.conj().T, A)


def test_lsoda():
    import scipy.integrate as integrate
    def exponential_decay(t, y):
        return -0.5 * y
    sol = integrate.solve_ivp(exponential_decay, [0, 10], [2, 4, 8], method="LSODA")
    assert_allclose(
        sol.t,
        [0, 0.062024821, 0.124049643, 0.458285574, 0.792521505, 1.126757437, 1.678003145, 2.229248854, 2.780494563, 3.331740272, 3.998992409, 4.666244546, 5.333496683, 6.00074882, 6.668000957, 7.335253093, 8.00250523, 8.669757367, 9.337009504, 10]
    )
    assert_allclose(
        sol.y,
        [
            [2, 1.939839064, 1.881487796, 1.591314435, 1.345925516, 1.138391324, 0.865131475, 0.656826895, 0.498564326, 0.378523424, 0.271259492, 0.194332522, 0.139215382, 0.099736933, 0.071452735, 0.051188968, 0.036672158, 0.026272231, 0.018821608, 0.013512558],
            [4, 3.879678129, 3.762975592, 3.182628871, 2.691851033, 2.276782647, 1.73026295 , 1.313653791, 0.997128652, 0.757046848, 0.542518984, 0.388665044, 0.278430763, 0.199473866, 0.142905471, 0.102377937, 0.073344316, 0.052544462, 0.037643216, 0.027025115],
            [8, 7.759356258, 7.525951184, 6.365257742, 5.383702066, 4.553565295, 3.4605259  , 2.627307582, 1.994257305, 1.514093696, 1.085037968, 0.777330087, 0.556861527, 0.398947731, 0.285810941, 0.204755873, 0.146688631, 0.105088924, 0.075286431, 0.05405023 ]
        ]
    )


def test_sparse():
    import scipy
    A = scipy.sparse.csc_array([[1, 0, 0.1], [0, 0.2, 0], [1, 0, 2]])
    Ainv = scipy.sparse.linalg.inv(A)
    assert_allclose(A.todense(), [[1, 0, 0.1], [0, 0.2, 0], [1, 0, 2]])
    assert_allclose(Ainv.todense(), [
        [1.052631579, 0, -0.052631579],
        [0, 5, 0],
        [-0.526315789, 0, 0.526315789]
    ])
    b = np.array([1.1, 0.2, -0.3])
    soln = scipy.sparse.linalg.spsolve(A, b)
    assert_allclose(soln, [1.173684211, 1, -0.736842105])

    # Repeat using superlu
    lu = scipy.sparse.linalg.splu(A)
    soln = lu.solve(b)
    assert_allclose(soln, [1.173684211, 1, -0.736842105])


def test_special():
    import scipy.special as special
    val = special.jv(2.5, 2.0)
    assert_allclose(val, 0.223924531)


# The parts of scipy with threads of their own: scipy.fft, HiGHS (linprog,
# milp), mmread / mmwrite. In this order: each test says what the ones before
# it left taken.


def fft_threads(thread_pool):
    """scipy.fft (ducc) makes a pool of cores - 1 threads at the first
    transform and keeps it; the calling thread is the last one."""
    return thread_pool.cores - 1


def highs_threads(thread_pool):
    """HiGHS starts its scheduler at the first solve of a thread and keeps
    it: a worker per two cores, the calling thread is one of them."""
    return (thread_pool.cores + 1) // 2 - 1


def dct2(x):
    # DCT-II as scipy defines it, written out
    n = len(x)
    k = np.arange(n)
    return 2 * np.cos(np.pi * np.outer(k, 2 * k + 1) / (2 * n)) @ x


def check_fft(**workers):
    import scipy.fft

    assert_allclose(scipy.fft.fft(SIGNAL, **workers), np.fft.fft(SIGNAL))
    assert_allclose(scipy.fft.rfft(SIGNAL, **workers), np.fft.rfft(SIGNAL))
    # many transforms in one call: what scipy.fft splits over its workers
    assert_allclose(scipy.fft.fft(IMAGE, axis=1, **workers), np.fft.fft(IMAGE, axis=1))
    assert_allclose(scipy.fft.fft2(IMAGE, **workers), np.fft.fft2(IMAGE))
    assert_allclose(scipy.fft.dct(SIGNAL[:256], **workers), dct2(SIGNAL[:256]))
    assert_allclose(scipy.fft.idct(scipy.fft.dct(IMAGE, **workers), **workers), IMAGE)


def seconds(function, repeat=5):
    times = []
    for _ in range(repeat):
        start = time.perf_counter()
        function()
        times.append(time.perf_counter() - start)
    return min(times)


@pytest.mark.threads
def test_fft_keeps_a_thread_less_than_cores(thread_pool):
    import scipy.fft

    # nothing of scipy took a thread so far
    assert thread_pool.free() == thread_pool.size
    check_fft()
    # the pool of ducc is made at the first transform, also for one worker
    assert thread_pool.free() == thread_pool.size - fft_threads(thread_pool)
    # and it is used: the rows of a large array take less time with it (ducc
    # has nothing that says which thread worked)
    assert_allclose(scipy.fft.fft(LARGE, axis=1, workers=-1), np.fft.fft(LARGE, axis=1))
    # (tried for a while: on a busy machine, as in CI right after the
    # libraries were loaded, there was no gain for a second)
    for _ in range(15):
        one = seconds(lambda: scipy.fft.fft(LARGE, axis=1, workers=1))
        all_cores = seconds(lambda: scipy.fft.fft(LARGE, axis=1, workers=thread_pool.cores))
        if all_cores < 0.8 * one:
            break
        time.sleep(1)
    else:
        pytest.fail(f"{thread_pool.cores} workers: {all_cores:.4f} s, 1 worker: {one:.4f} s")
    assert thread_pool.free() == thread_pool.size - fft_threads(thread_pool)


@pytest.mark.parametrize("workers", [None, 1, 2, 64, -1])
def test_fft(workers, request):
    # (also without threads) more workers than ducc has threads is not an
    # error; its pool does not grow
    check_fft(**({} if workers is None else {"workers": workers}))
    if sys._emscripten_info.pthreads:
        thread_pool = request.getfixturevalue("thread_pool")
        assert thread_pool.free() == thread_pool.size - fft_threads(thread_pool)


def test_fft_set_workers_and_fftconvolve():
    import scipy.fft
    import scipy.signal

    with scipy.fft.set_workers(64):
        check_fft()
    a, b = SIGNAL[:1000], SIGNAL[1000:1300]
    assert_allclose(scipy.signal.fftconvolve(a, b), np.convolve(a, b))


@pytest.mark.in_thread
def test_fft_in_a_thread(thread_pool):
    check_fft(workers=2)
    assert thread_pool.free() == thread_pool.size - 1 - fft_threads(thread_pool)


def solve_lp(i=0):
    from scipy.optimize import linprog

    # maximize x + 2y with x + y <= 4 + i, x <= 3, y <= 2
    result = linprog([-1, -2], A_ub=[[1, 1]], b_ub=[4 + i], bounds=[(0, 3), (0, 2)], method="highs")
    assert result.status == 0, result.message
    return result.x


def solve_mip():
    from scipy.optimize import Bounds, LinearConstraint, milp

    # maximize x + 2y with 2x + 2y <= 7 and integers from 0 to 3: (0, 3)
    result = milp(
        [-1, -2],
        constraints=LinearConstraint([[2, 2]], ub=[7]),
        integrality=[1, 1],
        bounds=Bounds(0, 3),
    )
    assert result.status == 0, result.message
    return result


def test_highs():
    assert_allclose(solve_lp(), [2, 2])
    result = solve_mip()
    assert_allclose(result.fun, -6)
    assert_allclose(result.x, [0, 3])


@pytest.mark.threads
def test_highs_keeps_its_scheduler(thread_pool):
    # (started by the test above) none with the 2 cores of a kernel
    kept = fft_threads(thread_pool) + highs_threads(thread_pool)
    assert_allclose(solve_lp(), [2, 2])
    assert thread_pool.free() == thread_pool.size - kept


def matrices():
    import scipy.sparse

    rng = np.random.default_rng(1)
    return [rng.random((300, 200)), scipy.sparse.random_array((2000, 1000), density=0.02, rng=rng, format="coo")]


def as_array(matrix):
    return matrix if isinstance(matrix, np.ndarray) else matrix.toarray()


def test_mmwrite_mmread():
    import scipy.io

    for matrix in matrices():
        target = io.BytesIO()
        scipy.io.mmwrite(target, matrix)
        target.seek(0)
        assert_allclose(as_array(scipy.io.mmread(target, spmatrix=False)), as_array(matrix))


class Stream(io.BytesIO):
    """Notes how many threads of the pool are taken while mmread / mmwrite
    use it: the calling thread reads and writes, the others parse and format.
    (In three calls only: each count ends with a thread start that fails,
    and the runtime loses the 32 MiB stack of each of those for good, see
    KNOWN_ISSUES.md.)"""

    def __init__(self, thread_pool, data=b""):
        super().__init__(data)
        self.thread_pool = thread_pool
        self.calls = 0
        self.taken = set()

    def note(self):
        self.calls += 1
        if self.calls in (2, 4, 8):
            self.taken.add(self.thread_pool.size - self.thread_pool.free())

    def read(self, *args):
        self.note()
        return super().read(*args)

    def readinto(self, *args):
        self.note()
        return super().readinto(*args)

    def write(self, data):
        self.note()
        return super().write(data)


def mm_round_trip(thread_pool):
    """the highest number of taken threads seen in mmwrite and in mmread"""
    import scipy.io

    matrix = matrices()[1]
    target = Stream(thread_pool)
    scipy.io.mmwrite(target, matrix)
    source = Stream(thread_pool, target.getvalue())
    assert_allclose(as_array(scipy.io.mmread(source, spmatrix=False)), as_array(matrix))
    return max(target.taken), max(source.taken)


@pytest.mark.threads
def test_mmwrite_mmread_take_a_thread_per_core_and_give_them_back(thread_pool):
    kept = fft_threads(thread_pool) + highs_threads(thread_pool)
    # each call makes a pool of its own, of the threads that are left
    during = kept + min(thread_pool.cores, thread_pool.size - kept)
    assert mm_round_trip(thread_pool) == (during, during)
    assert thread_pool.free() == thread_pool.size - kept


@pytest.mark.threads
def test_mmwrite_mmread_more_threads_than_free(thread_pool, monkeypatch):
    import scipy.io._fast_matrix_market

    # (ended the program) they take the threads there are
    kept = fft_threads(thread_pool) + highs_threads(thread_pool)
    monkeypatch.setattr(scipy.io._fast_matrix_market, "PARALLELISM", thread_pool.size + 4)
    assert mm_round_trip(thread_pool) == (thread_pool.size, thread_pool.size)
    assert thread_pool.free() == thread_pool.size - kept


@pytest.mark.threads
def test_mmwrite_mmread_without_a_free_thread(thread_pool):
    # every thread is busy: on the calling thread
    kept = fft_threads(thread_pool) + highs_threads(thread_pool)
    stop = threading.Event()
    busy = [threading.Thread(target=stop.wait) for _ in range(thread_pool.size - kept)]
    for thread in busy:
        thread.start()
    try:
        test_mmwrite_mmread()
    finally:
        stop.set()
        for thread in busy:
            thread.join()
    assert thread_pool.free() == thread_pool.size - kept


@pytest.mark.threads
def test_python_threads_after_all_that(thread_pool):
    import scipy.fft

    # the threads that are left; each computes transforms of its own sizes
    # (scipy.fft shares its plans and its threads between them) and solves a
    # linear program (with a scheduler of its own, or a smaller one)
    kept = fft_threads(thread_pool) + highs_threads(thread_pool)
    count = thread_pool.size - kept
    results = [None] * count
    all_started = threading.Barrier(count)

    def work(i):
        all_started.wait()
        for n in range(100 + i, 400, 4):
            x = SIGNAL[:n]
            assert_allclose(scipy.fft.fft(x, workers=2), np.fft.fft(x))
        assert_allclose(scipy.fft.fft(IMAGE, axis=1, workers=2), np.fft.fft(IMAGE, axis=1))
        results[i] = solve_lp(i)

    for _ in range(2):
        threads = [threading.Thread(target=work, args=(i,)) for i in range(count)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        assert_allclose(results, [[min(2 + i, 3), 2] for i in range(count)])
        assert thread_pool.free() == thread_pool.size - kept
