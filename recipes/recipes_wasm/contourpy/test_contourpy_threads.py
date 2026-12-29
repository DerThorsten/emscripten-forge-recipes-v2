import math
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# contourpy is not imported at the top of this file: the first test has to be
# the first import, and it runs in a Python thread (threads flavor)


def grid(n):
    import numpy as np

    x, y = np.meshgrid(np.linspace(-2, 2, n), np.linspace(-2, 2, n))
    return x, y, x**2 + y**2


def work(n):
    """The circle of radius 1 as a contour line of x**2 + y**2; plain data."""
    import numpy as np
    from contourpy import contour_generator

    x, y, z = grid(n)
    lines = contour_generator(x, y, z, name="serial").lines(1.0)
    points = lines[0]
    px, py = points[:, 0], points[:, 1]
    area = 0.5 * abs(float(np.sum(px[:-1] * py[1:] - px[1:] * py[:-1])))
    radius = np.hypot(px, py)
    return (
        len(lines),
        len(points),
        bool((points[0] == points[-1]).all()),  # closed
        round(float(radius.min()), 12),
        round(float(radius.max()), 12),
        round(area, 12),
    )


def known_results():
    import contourpy

    assert contourpy._contourpy.__name__ == "contourpy._contourpy"
    count, points, closed, low, high, area = work(201)
    assert (count, closed) == (1, True)
    assert points > 200
    # the points are between grid points, the true line is a circle
    assert 0.9999 < low <= high <= 1.0 + 1e-12
    assert abs(area - math.pi) < 1e-3


def chunked(name, n, **kwargs):
    from contourpy import contour_generator

    x, y, z = grid(n)
    generator = contour_generator(
        x, y, z, name=name, line_type="ChunkCombinedOffset", chunk_size=50, **kwargs
    )
    points, offsets = generator.lines(1.0)
    as_lists = lambda arrays: [None if a is None else a.tolist() for a in arrays]
    return generator, as_lists(points), as_lists(offsets)


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "contourpy" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [201, 301, 401, 501]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_threaded_algorithm(thread_pool):
    # the algorithm "threaded" starts threads of its own: 2 of the pool of 4
    serial, serial_points, serial_offsets = chunked("serial", 401)
    assert serial.chunk_count == (8, 8)

    threaded, points, offsets = chunked("threaded", 401, thread_count=2)
    assert threaded.thread_count == 2
    assert points == serial_points
    assert offsets == serial_offsets
    assert any(p is not None for p in points)

    # and they are given back
    assert thread_pool.free() == thread_pool.size


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(201)
    assert thread_pool.free() == thread_pool.size
