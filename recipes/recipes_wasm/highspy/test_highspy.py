import sys
import threading
from importlib.metadata import version

import pytest


@pytest.fixture
def highspy():
    import highspy

    return highspy


def lp(highspy, bound=3, threads=None):
    # maximize x + y s.t. x + 2y <= 4, x <= bound, x, y >= 0
    h = highspy.Highs()
    h.silent()
    if threads:
        h.setOptionValue("threads", threads)
    x = h.addVariable(lb=0, ub=bound)
    y = h.addVariable(lb=0)
    h.addConstr(x + 2 * y <= 4)
    h.maximize(x + y)
    return h


def mip(highspy, threads=None):
    # maximize 3a + 4b + 5c s.t. 2a + 3b + 4c <= 5  ->  7 at a = b = 1, c = 0
    h = highspy.Highs()
    h.silent()
    if threads:
        h.setOptionValue("threads", threads)
    a, b, c = h.addBinaries(3, obj=0)
    h.addConstr(2 * a + 3 * b + 4 * c <= 5)
    h.maximize(3 * a + 4 * b + 5 * c)
    return h


def objective(h):
    return h.getInfo().objective_function_value


def scheduler_threads(thread_pool):
    """The threads HiGHS starts at the first solve of a thread: its scheduler
    has one worker per two cores, and the calling thread is one of them. None
    with the 2 cores of a kernel."""
    return (thread_pool.cores + 1) // 2 - 1


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "highspy" not in sys.modules
    import highspy

    assert objective(lp(highspy)) == pytest.approx(3.5)
    assert objective(mip(highspy)) == pytest.approx(7)
    # a thread that solves has a scheduler of its own (and this thread is one)
    assert thread_pool.free() == thread_pool.size - 1 - scheduler_threads(thread_pool)


@pytest.mark.threads
def test_a_thread_that_ended_gave_its_scheduler_back(thread_pool):
    assert thread_pool.free() == thread_pool.size


def test_version(highspy):
    h = highspy.Highs()
    assert h.version() == version("highspy")


def test_minimize_free_variables(highspy):
    # minimize x2 s.t. x2 - x1 >= 2, x1 + x2 >= 0  ->  optimum x1 = -1, x2 = 1
    h = highspy.Highs()
    h.silent()
    x1 = h.addVariable(lb=-h.inf)
    x2 = h.addVariable(lb=-h.inf)
    h.addConstrs(x2 - x1 >= 2, x1 + x2 >= 0)
    h.minimize(x2)
    assert abs(h.val(x1) - (-1.0)) < 1e-6
    assert abs(h.val(x2) - 1.0) < 1e-6


def test_maximize_bounded_lp(highspy):
    h = lp(highspy)
    assert h.getSolution().col_value == pytest.approx([3, 0.5], abs=1e-6)
    assert objective(h) == pytest.approx(3.5, abs=1e-6)


def test_binary_knapsack(highspy):
    h = mip(highspy)
    assert [round(value) for value in h.getSolution().col_value] == [1, 1, 0]
    assert objective(h) == pytest.approx(7, abs=1e-6)


@pytest.mark.no_threads
def test_no_second_thread(highspy):
    # (ended the program) HiGHS does not solve with another number of threads
    # than asked for, and says so
    h = mip(highspy, threads=2)
    assert h.getModelStatus() == highspy.HighsModelStatus.kNotset
    highspy.Highs.resetGlobalScheduler(True)
    assert objective(mip(highspy)) == pytest.approx(7)


@pytest.mark.threads
def test_keeps_its_scheduler(highspy, thread_pool):
    # started by the tests above, at the first solve of this thread
    assert objective(mip(highspy)) == pytest.approx(7)
    assert thread_pool.free() == thread_pool.size - scheduler_threads(thread_pool)
    # and given back when asked
    highspy.Highs.resetGlobalScheduler(True)
    assert thread_pool.free() == thread_pool.size


@pytest.mark.threads
def test_two_threads(highspy, thread_pool):
    h = mip(highspy, threads=2)
    assert h.getModelStatus() == highspy.HighsModelStatus.kOptimal
    assert objective(h) == pytest.approx(7)
    assert thread_pool.free() == thread_pool.size - 1
    highspy.Highs.resetGlobalScheduler(True)
    assert thread_pool.free() == thread_pool.size


@pytest.mark.threads
def test_more_threads_than_free(highspy, thread_pool):
    # (build 0 ended the program) the scheduler takes the threads there are;
    # HiGHS does not solve with another number than asked for, and says so
    h = mip(highspy, threads=thread_pool.size + 2)
    assert h.getModelStatus() == highspy.HighsModelStatus.kNotset
    assert thread_pool.free() == 0
    highspy.Highs.resetGlobalScheduler(True)
    assert thread_pool.free() == thread_pool.size
    # and with its own number again
    assert objective(mip(highspy)) == pytest.approx(7)
    assert thread_pool.free() == thread_pool.size - scheduler_threads(thread_pool)


@pytest.mark.threads
def test_python_threads_solving(highspy, thread_pool):
    # as many as fit, each with its scheduler; one more gets a smaller one
    kept = scheduler_threads(thread_pool)
    count = (thread_pool.size - kept) // (1 + kept)
    results = [None] * (count + 1)

    def work(i):
        results[i] = (objective(lp(highspy, i)), objective(mip(highspy)))

    for _ in range(2):
        threads = [threading.Thread(target=work, args=(i,)) for i in range(count)]
        for thread in threads:
            thread.start()
        if thread_pool.free():
            threads.append(threading.Thread(target=work, args=(count,)))
            threads[-1].start()
        for thread in threads:
            thread.join()
        # x = min(i, 4), y = (4 - x) / 2
        for i in range(len(threads)):
            assert results[i] == (pytest.approx(min(i, 4) + (4 - min(i, 4)) / 2), pytest.approx(7))
        assert thread_pool.free() == thread_pool.size - kept
