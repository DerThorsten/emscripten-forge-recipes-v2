import os
import sys
import threading
import time

import jax
import jax.numpy as jnp
import numpy as np
import pytest

# The ABI flavor of the runtime and of jaxlib: with or without threads.
THREADS = sys._emscripten_info.pthreads
TIMEOUT = 120  # seconds; a deadlock fails a test instead of hanging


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
# runtime of this test has 16. All but 4 are kept busy (importing jax starts no
# thread) until the last test, so that the tests run as code in a notebook does.
BUSY = park(free_threads() - 4)
SMALL = np.arange(1024, dtype=np.float32) / 1024
LARGE = np.arange(1 << 24, dtype=np.float32) / (1 << 24)


@jax.jit
def small_many_times(x):
    # 100000 * 1024 sines, about a quarter of a second. One small step after
    # the other: XLA does not split this over its compute threads.
    return jnp.sum(jax.lax.fori_loop(0, 100000, lambda i, v: jnp.sin(v + 1), x))


@jax.jit
def large_once(x):
    # 4 * 2**24 sines in one operation, which XLA splits over its compute threads
    return jnp.sum(jnp.sin(jnp.sin(jnp.sin(jnp.sin(x + 1) + 1) + 1) + 1))


def seconds(function, x):
    function(x).block_until_ready()  # compiles
    best = float("inf")
    for _ in range(5):
        start = time.perf_counter()
        function(x).block_until_ready()
        best = min(best, time.perf_counter() - start)
    return best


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


def test_xla_starts_its_threads():
    assert free_threads() == (4 if THREADS else 0)
    # the first computation creates the CPU client
    np.testing.assert_allclose(jax.jit(jnp.sum)(SMALL), SMALL.sum())
    if THREADS:
        # jax (our patch) counted 4 free threads and took half of them as
        # compute threads (needs 2 cores); XLA started these and one
        # dispatch thread: 3 threads are gone from the pool of the runtime
        assert os.environ["PJRT_NPROC"] == "2"
        assert free_threads() == 1
    else:
        assert "PJRT_NPROC" not in os.environ


def test_async_dispatch():
    # threads flavor: the call returns while a thread of XLA computes
    result = small_many_times(SMALL)
    assert result.is_ready() != THREADS
    result.block_until_ready()
    assert result.is_ready() and np.isfinite(result)


def test_compute_threads_work_at_the_same_time():
    # The time for one sine is the same in both functions on one thread (no
    # threads flavor: ratio 0.97 to 1.00). With 2 compute threads the large
    # operation needs half the time per sine.
    small = seconds(small_many_times, SMALL) / (100000 * 1024)
    large = seconds(large_once, LARGE) / (4 << 24)
    print(f"ns per sine: small {small * 1e9:.2f}, large {large * 1e9:.2f}")
    if THREADS:
        assert large < 0.75 * small
    else:
        assert large > 0.8 * small


def test_large_operations():
    rng = np.random.default_rng(0)
    a = rng.random((512, 512), dtype=np.float32)
    b = rng.random((512, 512), dtype=np.float32)
    np.testing.assert_allclose(jax.jit(jnp.matmul)(a, b), a @ b, rtol=1e-4)
    np.testing.assert_allclose(
        jax.jit(lambda a: jnp.sum(jnp.sin(a) * jnp.cos(a), axis=1))(a),
        (np.sin(a) * np.cos(a)).sum(axis=1),
        rtol=1e-4,
    )
    image = rng.random((1, 8, 128, 128), dtype=np.float32)
    kernel = np.ones((8, 8, 3, 3), dtype=np.float32)
    result = jax.jit(lambda x, k: jax.lax.conv(x, k, (1, 1), "VALID"))(image, kernel)
    windows = np.lib.stride_tricks.sliding_window_view(image[0], (3, 3), axis=(1, 2))
    expected = windows.sum(axis=(0, 3, 4))
    np.testing.assert_allclose(result[0], np.broadcast_to(expected, (8, 126, 126)), rtol=1e-4)


def test_no_other_threads():
    # What a notebook did when XLA aborted in a kernel: one thread of the
    # runtime is free, and a pool inside XLA (it has more than the two of the
    # CPU client: constant folding, sorting, ...) wanted one thread per core.
    a = jax.random.normal(jax.random.key(0), (1000, 1000))
    product = jax.jit(lambda a: a @ a)(a)
    b = np.asarray(a)
    np.testing.assert_allclose(product, b @ b, atol=1e-2)
    filled = [jnp.full(2_000_000, float(i)) for i in range(4)]
    loop = jax.jit(lambda x: jax.lax.fori_loop(0, 60, lambda i, v: jnp.sqrt(v * v + 1.0), x).sum())
    assert all(np.isfinite(float(loop(x))) for x in filled)
    constant = np.random.default_rng(0).random(1 << 16, dtype=np.float32)
    np.testing.assert_array_equal(jax.jit(lambda: jnp.sort(jnp.asarray(constant)))(), np.sort(constant))
    if THREADS:
        assert free_threads() == 1


def test_cpu_jit_and_grad():
    assert jax.default_backend() == "cpu"
    x = np.arange(4, dtype=np.float32)
    value, gradient = jax.jit(jax.value_and_grad(lambda x: jnp.sum(x * x)))(x)
    np.testing.assert_allclose(value, 14.0)
    np.testing.assert_allclose(gradient, 2 * x)


def test_random_and_lapack():
    values = jax.random.uniform(jax.random.key(0), (8,))
    assert np.isfinite(np.asarray(values)).all()
    matrix = np.array([[4.0, 1.0], [1.0, 3.0]], dtype=np.float32)
    rhs = np.array([1.0, 2.0], dtype=np.float32)
    result = jax.jit(jnp.linalg.solve)(matrix, rhs)
    np.testing.assert_allclose(result, np.linalg.solve(matrix, rhs), rtol=1e-5)


def test_stablehlo_export():
    from jax import export

    exported = export.export(jax.jit(lambda x: x * x + 1))(
        jax.ShapeDtypeStruct((4,), jnp.float32)
    )
    assert "stablehlo.multiply" in exported.mlir_module()


def test_python_threads():
    if not THREADS:
        with pytest.raises(RuntimeError, match="can't start new thread"):
            threading.Thread(target=print).start()
        return
    unpark(*BUSY)  # this test needs 4 threads of its own
    # each thread traces, compiles and runs its own function
    results = run_in_threads(lambda i: float(jax.jit(lambda x: jnp.sum(x) * (i + 1))(SMALL)), 4)
    np.testing.assert_allclose(results, [SMALL.sum() * (i + 1) for i in range(4)], rtol=1e-5)
    # one function, first called by 4 threads at the same time, then again
    function = jax.jit(jax.value_and_grad(lambda x: jnp.sum(jnp.sin(x) ** 2)))
    for _ in range(2):
        for value, gradient in run_in_threads(lambda i: function(SMALL), 4):
            np.testing.assert_allclose(value, (np.sin(SMALL) ** 2).sum(), rtol=1e-4)
            np.testing.assert_allclose(gradient, np.sin(2 * SMALL), rtol=1e-4, atol=1e-5)
