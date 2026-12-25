"""torch with 4 free threads in the runtime, as a kernel in the browser has."""
import os
import sys
import threading

import numpy as np
import pytest
import torch

# a Python with threads (the pthreads flavor)
THREADS = bool(getattr(sys._emscripten_info, "pthreads", False))
pytestmark = pytest.mark.skipif(not THREADS, reason="no threads in this flavor")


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
    """How many threads the runtime can still start."""
    parked = park(64)
    unpark(*parked)
    return len(parked[1])


# The runtime of this test has a pool of 16 threads, a kernel in the browser
# (xeus-python) has 4: all but 4 are kept busy. Importing torch starts none.
BUSY = park(free_threads() - 4)
# torch splits work on this over its threads (made with numpy: no thread yet)
BIG = torch.from_numpy(np.linspace(0.0, 1.0, 4_000_000, dtype=np.float32))
BIG_SUM = pytest.approx(1838790.75, rel=1e-4)  # torch.sin(BIG).sum()


def jit_fork(x):
    # TorchScript's fork runs in the inter-op pool
    @torch.jit.script
    def forked(x: torch.Tensor) -> torch.Tensor:
        futures = [torch.jit.fork(torch.sin, x) for _ in range(6)]
        return torch.stack([torch.jit.wait(f) for f in futures]).sum()

    return forked(x).item()


def test_defaults():
    # both pools: the number of cores the runtime reports
    assert free_threads() == 4
    assert torch.get_num_threads() == os.cpu_count()
    assert torch.get_num_interop_threads() == os.cpu_count()
    # A kernel with its 4 threads reports 2 cores; the runtime of pytester
    # has 16 threads and reports more. The test says 2 the way a user would
    # (a site: the option numLogicalCores of the runtime).
    torch.set_num_threads(2)
    torch.set_num_interop_threads(2)


def test_parallel_operation():
    assert torch.sin(BIG).sum().item() == BIG_SUM
    # the intra-op pool: the calling thread and one thread of the runtime
    assert torch.get_num_threads() == 2
    assert free_threads() == 3


def test_jit_fork_after_parallel_operation():
    # (aborted the runtime: both pools wanted 4 threads)
    assert jit_fork(BIG[:1000]) == pytest.approx(6 * torch.sin(BIG[:1000]).sum().item())
    # the inter-op pool: 2 threads of the runtime (the calling one waits)
    assert torch.get_num_interop_threads() == 2
    assert free_threads() == 1


def test_set_num_threads_after_work_started():
    # too late, as everywhere: torch warns and keeps its pool
    with pytest.warns(UserWarning, match="Cannot set number of intraop threads"):
        torch.set_num_threads(8)
    assert torch.get_num_threads() == 2
    assert torch.sin(BIG).sum().item() == BIG_SUM
    assert free_threads() == 1


@pytest.mark.skipif(
    sys.version_info >= (3, 15),
    reason="torch.compile refuses Python 3.15+ (torch/__init__.py)",
)
def test_compile_big_tensor():
    # (inductor wrote an OpenMP loop for a tensor this big: did not compile)
    def function(x):
        return torch.sin(x) * 3 + torch.cos(x)

    python_threads = threading.active_count()
    torch.testing.assert_close(torch.compile(function)(BIG), function(BIG))
    # (the compiler ran in a thread of its own, which stayed)
    assert threading.active_count() == python_threads
    assert free_threads() == 1


def test_python_thread_afterwards():
    # both pools of torch exist: one thread of the 4 is left
    assert free_threads() == 1
    results = []
    thread = threading.Thread(target=lambda: results.append(torch.sin(BIG).sum().item()))
    thread.start()
    thread.join(120)
    assert not thread.is_alive(), "deadlock"
    assert results == [BIG_SUM]
    unpark(*BUSY)
