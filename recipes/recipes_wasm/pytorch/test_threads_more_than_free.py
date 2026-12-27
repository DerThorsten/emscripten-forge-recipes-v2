"""torch is asked for more threads than the runtime has, and the inter-op
pool starts before the intra-op one. A runtime of its own: the pools of torch
are made once."""
import threading
import warnings

import numpy as np
import pytest

VALUES = np.linspace(0.0, 1.0, 4_000_000, dtype=np.float32)
BIG_SUM = pytest.approx(1838790.75, rel=1e-4)  # sin(VALUES).sum()


@pytest.mark.threads
def test_more_threads_than_free(thread_pool):
    import torch

    big = torch.from_numpy(VALUES)
    count = thread_pool.size + 4
    # (allowed before the first parallel work)
    torch.set_num_threads(count)
    torch.set_num_interop_threads(count)
    assert torch.get_num_threads() == count
    assert torch.get_num_interop_threads() == count
    assert thread_pool.free() == thread_pool.size

    @torch.jit.script
    def forked(x: torch.Tensor) -> torch.Tensor:
        futures = [torch.jit.fork(torch.sin, x) for _ in range(6)]
        return torch.stack([torch.jit.wait(f) for f in futures]).sum()

    # the inter-op pool takes the threads that are there: all of them
    small = big[:1000]
    assert forked(small).item() == pytest.approx(6 * torch.sin(small).sum().item())
    assert torch.get_num_interop_threads() == thread_pool.size
    assert thread_pool.free() == 0

    # (ended the program; after jit.fork: "thread constructor failed") the
    # intra-op pool gets none: the calling thread does the work, torch warns
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        assert torch.sin(big).sum().item() == BIG_SUM
    message = f"0 of {count - 1} threads"
    assert any(message in str(warning.message) for warning in caught), caught
    assert torch.get_num_threads() == 1
    assert torch.sin(big).sum().item() == BIG_SUM
    assert forked(small).item() == pytest.approx(6 * torch.sin(small).sum().item())

    # torch has every thread: Python says so, nothing ends
    assert thread_pool.free() == 0
    with pytest.raises(RuntimeError, match="can't start new thread"):
        threading.Thread(target=print).start()
