import sys
import threading

import pytest

# The ABI flavor of the runtime and of highspy: with or without threads.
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
# runtime of this test has 16. All but 4 are kept busy, so that the tests run
# as code in a notebook does. (highspy 1.16.0 build 0 started a thread per
# two cores at the first solve and kept them.)
BUSY = park(free_threads() - 4)
FREE = 4 if THREADS else 0

import highspy  # noqa: E402


def teardown_module():
    unpark(*BUSY)


def solve_lp(bound=3):
    # maximize x + y s.t. x + 2y <= 4, x <= bound, x, y >= 0
    h = highspy.Highs()
    h.silent()
    x = h.addVariable(lb=0, ub=bound)
    y = h.addVariable(lb=0)
    h.addConstr(x + 2 * y <= 4)
    h.maximize(x + y)
    return h.getInfo().objective_function_value


def solve_mip():
    # maximize 3a + 4b + 5c s.t. 2a + 3b + 4c <= 5  ->  7 at a = b = 1, c = 0
    h = highspy.Highs()
    h.silent()
    a, b, c = h.addBinaries(3, obj=0)
    h.addConstr(2 * a + 3 * b + 4 * c <= 5)
    h.maximize(3 * a + 4 * b + 5 * c)
    return h.getInfo().objective_function_value


def test_solving_keeps_no_thread():
    assert free_threads() == FREE
    assert solve_lp() == pytest.approx(3.5)
    assert free_threads() == FREE
    assert solve_mip() == pytest.approx(7)
    assert free_threads() == FREE


def test_python_threads_after_solving():
    if not THREADS:
        with pytest.raises(RuntimeError, match="can't start new thread"):
            threading.Thread(target=print).start()
        return
    # the 4 threads of a kernel are all still there; each solves on its own
    results = [None] * 4

    def work(i):
        results[i] = (solve_lp(i), solve_mip())

    for _ in range(2):
        threads = [threading.Thread(target=work, args=(i,), daemon=True) for i in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(TIMEOUT)
        assert not any(thread.is_alive() for thread in threads), "deadlock"
        # x = i, y = (4 - i) / 2
        assert results == [(pytest.approx(2 + i / 2), pytest.approx(7)) for i in range(4)]
    assert free_threads() == FREE
