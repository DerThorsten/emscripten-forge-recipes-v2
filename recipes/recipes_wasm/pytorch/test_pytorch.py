import io
import os
import sys
import threading
import time

import numpy as np
import pytest

# torch splits work on this over the threads of its intra-op pool
VALUES = np.linspace(0.0, 1.0, 4_000_000, dtype=np.float32)
BIG_SUM = pytest.approx(1838790.75, rel=1e-4)  # sin(VALUES).sum()


@pytest.fixture
def torch():
    import torch

    return torch


@pytest.fixture
def big(torch):
    return torch.from_numpy(VALUES)


def intra_op_threads(thread_pool):
    """The intra-op pool (parallel loops inside an operation): made at the
    first operation that could use it and kept; one thread per core, and the
    calling thread is one of them."""
    return thread_pool.cores - 1


def inter_op_threads(thread_pool):
    """The inter-op pool (torch.jit.fork): made at the first fork and kept;
    one thread per core, the calling thread waits."""
    return thread_pool.cores


def jit_fork(torch, x):
    @torch.jit.script
    def forked(x: torch.Tensor) -> torch.Tensor:
        futures = [torch.jit.fork(torch.sin, x) for _ in range(6)]
        return torch.stack([torch.jit.wait(f) for f in futures]).sum()

    return forked(x)


def seconds(function, repeat=5):
    times = []
    for _ in range(repeat):
        start = time.perf_counter()
        function()
        times.append(time.perf_counter() - start)
    return min(times)


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "torch" not in sys.modules
    import torch

    # the import starts no thread (this thread is one)
    assert thread_pool.free() == thread_pool.size - 1
    assert torch.get_num_threads() == os.cpu_count()
    assert torch.get_num_interop_threads() == os.cpu_count()
    # a parallel operation: the intra-op pool is made here, and stays
    assert torch.sin(torch.from_numpy(VALUES)).sum().item() == BIG_SUM
    assert thread_pool.free() == thread_pool.size - 1 - intra_op_threads(thread_pool)


def test_parallel_operations(torch, big):
    # (also without threads) large enough for torch to split the work
    np.testing.assert_allclose(torch.sin(big).numpy(), np.sin(VALUES), rtol=1e-4, atol=1e-5)
    matrix = torch.ones((600, 600))
    assert (matrix @ matrix)[0, 0].item() == 600.0
    # these use globals of libc10 and libtorch_cpu in the threads of the pool:
    # they fail when a thread has its own copy of a library (emscripten-core
    # patch 0015)
    assert torch.arange(4_000_000).sum().item() == 7999998000000
    assert abs(torch.linspace(0.0, 1.0, 4_000_000).sum().item() - 2_000_000) < 1


@pytest.mark.threads
def test_keeps_a_thread_less_than_cores(torch, big, thread_pool):
    assert "native thread pool" in torch.__config__.parallel_info()
    assert torch.get_num_threads() == thread_pool.cores
    assert thread_pool.free() == thread_pool.size - intra_op_threads(thread_pool)
    # and the pool is used: one call takes less time than the same work in
    # pieces too small for torch to split (torch has nothing that says which
    # thread worked, and its number of threads is fixed once it has worked)
    # (tried for a while: on a busy machine, as in CI right after the
    # libraries were loaded, there may be no gain for a second)
    pieces = big.split(16384)
    for _ in range(15):
        serial = seconds(lambda: [torch.sigmoid(piece) for piece in pieces])
        parallel = seconds(lambda: torch.sigmoid(big))
        if parallel < 0.8 * serial:
            break
        time.sleep(1)
    else:
        pytest.fail(f"at once: {parallel:.4f} s, in pieces: {serial:.4f} s")
    assert thread_pool.free() == thread_pool.size - intra_op_threads(thread_pool)


def test_cpu_configuration_and_numpy(torch):
    # the cores the runtime reports; without threads 1
    assert torch.get_num_threads() == os.cpu_count()
    assert torch.get_num_interop_threads() == os.cpu_count()
    assert sys._emscripten_info.pthreads or os.cpu_count() == 1
    assert not torch.cuda.is_available()
    values = np.arange(12, dtype=np.float32).reshape(3, 4)
    tensor = torch.from_numpy(values)
    tensor[0, 0] = 7
    assert values[0, 0] == 7
    np.testing.assert_allclose((tensor @ tensor.T).numpy(), values @ values.T)
    torch.manual_seed(42)
    first = torch.randn(1025)
    torch.manual_seed(42)
    torch.testing.assert_close(torch.randn(1025), first)


@pytest.mark.parametrize("dtype", ["float32", "float64", "complex64"])
def test_blas_and_lapack(torch, dtype):
    dtype = getattr(torch, dtype)
    matrix = torch.tensor([[4, 2], [2, 3]], dtype=dtype)
    rhs = torch.tensor([1, 2], dtype=dtype)
    torch.testing.assert_close(matrix @ torch.linalg.solve(matrix, rhs), rhs)
    lower = torch.linalg.cholesky(matrix)
    torch.testing.assert_close(lower @ lower.mH, matrix)
    q, r = torch.linalg.qr(matrix)
    torch.testing.assert_close(q @ r, matrix)
    u, s, vh = torch.linalg.svd(matrix)
    torch.testing.assert_close((u * s) @ vh, matrix)
    w, v = torch.linalg.eigh(matrix)
    torch.testing.assert_close((v * w) @ v.mH, matrix)


def test_autograd_training_and_serialization(torch):
    x = torch.linspace(-1, 1, 16)
    y = 2.5 * x - 0.75
    model = torch.nn.Linear(1, 1)
    with torch.no_grad():
        model.weight.zero_()
        model.bias.zero_()
    for _ in range(100):
        model.zero_grad()
        loss = (model(x[:, None]).ravel() - y).square().mean()
        loss.backward()
        with torch.no_grad():
            for parameter in model.parameters():
                parameter.add_(parameter.grad, alpha=-0.1)
    assert loss.item() < 1e-6
    stream = io.BytesIO()
    torch.save(model.state_dict(), stream)
    stream.seek(0)
    restored = torch.load(stream, weights_only=True)
    for name, value in model.state_dict().items():
        torch.testing.assert_close(restored[name], value)


def test_convolution_and_func(torch):
    image = torch.arange(25, dtype=torch.float32).reshape(1, 1, 5, 5)
    weights = torch.ones(1, 1, 3, 3)
    result = torch.relu(torch.nn.functional.conv2d(image, weights) - 60)
    expected = np.array([[0, 3, 12], [39, 48, 57], [84, 93, 102]], dtype=np.float32)
    np.testing.assert_allclose(result.numpy()[0, 0], expected)
    sample = torch.tensor([1., 2., 3.])
    torch.testing.assert_close(
        torch.func.jacrev(lambda value: value.square())(sample),
        torch.diag(2 * sample),
    )


@pytest.mark.threads
def test_blas_and_autograd_keep_no_thread(thread_pool):
    # (the tests above) OpenBLAS has no threads, autograd none on the CPU
    assert thread_pool.free() == thread_pool.size - intra_op_threads(thread_pool)


def test_jit_fork(torch):
    # TorchScript's fork: runs in the threads of the inter-op pool, without
    # threads in the calling thread
    x = torch.arange(1000.0)
    torch.testing.assert_close(jit_fork(torch, x), 6 * torch.sin(x).sum())
    assert torch.get_num_interop_threads() == os.cpu_count()


@pytest.mark.threads
def test_jit_fork_keeps_a_thread_per_core(thread_pool):
    # (the test above; build 4 ended the program here: both pools wanted 4)
    kept = intra_op_threads(thread_pool) + inter_op_threads(thread_pool)
    assert thread_pool.free() == thread_pool.size - kept


@pytest.mark.threads
def test_set_num_threads_after_work_started(torch, big, thread_pool):
    # too late, as everywhere: torch warns and keeps its pool
    with pytest.warns(UserWarning, match="Cannot set number of intraop threads"):
        torch.set_num_threads(thread_pool.size + 4)
    assert torch.get_num_threads() == thread_pool.cores
    assert torch.sin(big).sum().item() == BIG_SUM
    kept = intra_op_threads(thread_pool) + inter_op_threads(thread_pool)
    assert thread_pool.free() == thread_pool.size - kept


@pytest.mark.skipif(
    sys.version_info >= (3, 15),
    reason="torch.compile refuses Python 3.15+ (torch/__init__.py)",
)
def test_inductor_forward_and_backward(torch):
    from torch._inductor import wasm_compiler

    builds_before = len(wasm_compiler.builds)
    value = torch.arange(8, dtype=torch.float32, requires_grad=True)
    compiled = torch.compile(lambda x: x.square() + 2 * x, fullgraph=True)
    result = compiled(value)
    torch.testing.assert_close(result, value.square() + 2 * value)
    result.sum().backward()
    torch.testing.assert_close(value.grad, 2 * value.detach() + 2)
    assert len(wasm_compiler.builds) > builds_before


@pytest.mark.skipif(
    sys.version_info >= (3, 15),
    reason="torch.compile refuses Python 3.15+ (torch/__init__.py)",
)
def test_compile_big_tensor(torch, big):
    # (inductor wrote an OpenMP loop for a tensor this big: did not compile)
    def function(x):
        return torch.sin(x) * 3 + torch.cos(x)

    python_threads = threading.active_count()
    torch.testing.assert_close(torch.compile(function)(big), function(big))
    # (the compiler ran in a thread of its own, which stayed)
    assert threading.active_count() == python_threads


@pytest.mark.threads
def test_compile_keeps_no_thread(thread_pool):
    # (the tests above)
    kept = intra_op_threads(thread_pool) + inter_op_threads(thread_pool)
    assert thread_pool.free() == thread_pool.size - kept


@pytest.mark.in_thread
def test_python_thread_afterwards(torch, big, thread_pool):
    # both pools of torch exist: one thread is left, this one
    kept = intra_op_threads(thread_pool) + inter_op_threads(thread_pool)
    assert thread_pool.free() == thread_pool.size - kept - 1 == 0
    assert torch.sin(big).sum().item() == BIG_SUM
    x = torch.arange(1000.0)
    torch.testing.assert_close(jit_fork(torch, x), 6 * torch.sin(x).sum())
