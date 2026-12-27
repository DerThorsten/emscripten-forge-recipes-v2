import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# kiwisolver is not imported at the top of this file: the first test has to
# be the first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Lay out n boxes in a row, then drag the width; returns plain data."""
    from kiwisolver import (
        DuplicateConstraint,
        Solver,
        UnsatisfiableConstraint,
        Variable,
        strength,
    )

    solver = Solver()
    width = Variable("width")
    left = [Variable(f"left{i}") for i in range(n)]
    right = [Variable(f"right{i}") for i in range(n)]

    solver.addConstraint(left[0] == 0)
    solver.addConstraint(right[-1] == width)
    for i in range(n):
        # every box at least 10 wide, all the same width if possible
        solver.addConstraint(right[i] - left[i] >= 10)
        solver.addConstraint((right[i] - left[i] == right[0] - left[0]) | strength.strong)
    for i in range(1, n):
        solver.addConstraint(left[i] == right[i - 1] + 2)  # a gap of 2

    # errors are C++ exceptions inside. On a solver of their own: after an
    # unsatisfiable constraint kiwi can fail in suggestValue with an
    # exception that nothing catches (natively too), which ends the runtime
    other = Solver()
    first = left[0] == 0
    other.addConstraint(first)
    with pytest.raises(DuplicateConstraint):
        other.addConstraint(first)
    other.removeConstraint(first)
    other.addConstraint(left[0] >= 10)
    with pytest.raises(UnsatisfiableConstraint):
        other.addConstraint(left[0] <= 5)

    solver.addEditVariable(width, strength.medium)
    results = []
    for value in (n * 30, n * 50, 1):  # 1: too narrow, the minimum wins
        solver.suggestValue(width, value)
        solver.updateVariables()
        results.append(
            (width.value(), right[0].value() - left[0].value(), left[-1].value())
        )
    return results


def known_results():
    # 4 boxes, 3 gaps of 2: (width - 6) / 4 per box
    assert work(4) == [
        (120.0, 28.5, 91.5),
        (200.0, 48.5, 151.5),
        (46.0, 10.0, 36.0),
    ]


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "kiwisolver" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [20, 30, 40, 50]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_solver_of_another_thread():
    from kiwisolver import Solver, Variable

    x = Variable("x")
    y = Variable("y")
    solver = Solver()
    solver.addConstraint(x + y == 10)

    def finish():
        solver.addConstraint(x - y == 2)
        solver.updateVariables()
        return x.value(), y.value()

    with ThreadPoolExecutor(max_workers=1) as pool:
        assert pool.submit(finish).result() == (6, 4)
    assert (x.value(), y.value()) == (6, 4)


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(4)
    assert thread_pool.free() == thread_pool.size


def test_solve():
    from kiwisolver import Solver, Variable

    x = Variable("x")
    y = Variable("y")
    s = Solver()
    s.addConstraint(x + y == 10)
    s.addConstraint(x - y == 2)
    s.updateVariables()
    assert x.value() == 6
    assert y.value() == 4
