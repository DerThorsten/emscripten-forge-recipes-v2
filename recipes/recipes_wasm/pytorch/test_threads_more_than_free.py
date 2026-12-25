"""torch asks for more threads than the runtime has left (4, as a kernel in
the browser), and the inter-op pool starts before the intra-op one."""
import os
import sys
import threading
import warnings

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


# see test_threads.py
BUSY = park(free_threads() - 4)
BIG = torch.from_numpy(np.linspace(0.0, 1.0, 4_000_000, dtype=np.float32))
BIG_SUM = pytest.approx(1838790.75, rel=1e-4)  # torch.sin(BIG).sum()


# Nothing is set: both pools want as many threads as the runtime reports
# cores. The runtime of pytester reports up to 8 (half of its 16 threads, at
# most the cores of the machine) and has 4 threads left; not so in a kernel,
# where the cores are half of the threads.
CORES = os.cpu_count()
INTER = min(CORES, 4)  # what the inter-op pool gets
INTRA = min(CORES - 1, 4 - INTER)  # what the intra-op pool gets, after it


def test_jit_fork_first():
    assert torch.get_num_threads() == CORES
    assert torch.get_num_interop_threads() == CORES

    @torch.jit.script
    def forked(x: torch.Tensor) -> torch.Tensor:
        futures = [torch.jit.fork(torch.sin, x) for _ in range(6)]
        return torch.stack([torch.jit.wait(f) for f in futures]).sum()

    # the inter-op pool takes the threads that are left (8 cores: 4 of 8)
    small = BIG[:1000]
    assert forked(small).item() == pytest.approx(6 * torch.sin(small).sum().item())
    assert torch.get_num_interop_threads() == INTER
    assert free_threads() == 4 - INTER


def test_parallel_operation_with_the_threads_left():
    # (aborted the runtime; after jit.fork: "thread constructor failed")
    # The intra-op pool gets what is left (8 cores: 0 of 7, the calling
    # thread does the work).
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        assert torch.sin(BIG).sum().item() == BIG_SUM
    if INTRA < CORES - 1:
        message = f"{INTRA} of {CORES - 1} threads"
        assert any(message in str(warning.message) for warning in caught), caught
    assert torch.get_num_threads() == INTRA + 1
    assert free_threads() == 4 - INTER - INTRA
    assert torch.sin(BIG).sum().item() == BIG_SUM


def test_no_thread_left():
    # torch has all threads (4 cores or more): Python says so, nothing aborts
    if INTER + INTRA == 4:
        with pytest.raises(RuntimeError, match="can't start new thread"):
            threading.Thread(target=print).start()
    unpark(*BUSY)
    results = []
    thread = threading.Thread(target=lambda: results.append(torch.sin(BIG).sum().item()))
    thread.start()
    thread.join(120)
    assert not thread.is_alive(), "deadlock"
    assert results == [BIG_SUM]
