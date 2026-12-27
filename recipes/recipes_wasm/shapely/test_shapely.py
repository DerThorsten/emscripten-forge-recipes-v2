import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (shapely is not imported here: the first test imports it in a thread)


def work(seed):
    """vectorized GEOS calls (they release the GIL), an STRtree, a union and
    a WKB round trip of 2000 squares"""
    import numpy as np
    import shapely

    rng = np.random.default_rng(seed)
    corners = rng.uniform(0, 100, (2_000, 2))
    boxes = shapely.box(corners[:, 0], corners[:, 1], corners[:, 0] + 2, corners[:, 1] + 2)
    tree = shapely.STRtree(boxes)
    pairs = tree.query(boxes, predicate="intersects")
    overlap = shapely.area(shapely.intersection(boxes[pairs[0]], boxes[pairs[1]])).sum()
    union = shapely.union_all(boxes)
    back = shapely.from_wkb(shapely.to_wkb(boxes))
    assert shapely.equals(back, boxes).all()
    return (
        round(float(shapely.area(boxes).sum()), 6),
        pairs.shape[1],
        round(float(overlap), 6),
        round(float(union.area), 6),
        round(float(shapely.area(shapely.buffer(boxes[:50], 1.0)).sum()), 6),
    )


def known_results():
    import shapely
    from shapely import Point, Polygon

    a = Polygon([[0, 0], [2, 0], [2, 2], [0, 2]])
    b = Polygon([[1, 1], [3, 1], [3, 3], [1, 3]])
    assert a.intersection(b).area == pytest.approx(1.0)
    assert a.union(b).area == pytest.approx(7.0)
    assert a.contains(Point(0.5, 0.5)) and not a.contains(Point(2.5, 2.5))
    assert shapely.to_wkt(shapely.from_wkt("POINT (1 2)")) == "POINT (1 2)"
    assert Point(0, 0).distance(Point(3, 4)) == pytest.approx(5.0)
    # 2000 squares of area 4, and the union is smaller than their sum
    area, pairs, overlap, union, buffered = work(0)
    assert area == pytest.approx(8000.0)
    assert pairs >= 2000  # (each square intersects itself)
    assert 0 < union < area


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "shapely" not in sys.modules
    known_results()


def test_known_results():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    seeds = list(range(8))
    expected = [work(seed) for seed in seeds]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            assert list(pool.map(work, seeds)) == expected


@pytest.mark.threads
def test_geometry_made_in_another_thread():
    # GEOS has one context per thread: a geometry of one thread used in another
    import shapely

    with ThreadPoolExecutor(max_workers=1) as pool:
        made = pool.submit(lambda: shapely.Point(0, 0).buffer(1.0, quad_segs=64)).result()
    assert made.area == pytest.approx(3.14159, rel=1e-3)
    assert made.intersection(shapely.box(0, 0, 2, 2)).area == pytest.approx(3.14159 / 4, rel=1e-3)


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(0)
    assert thread_pool.free() == thread_pool.size


def test_import():
    import shapely
    import shapely.lib  # native extension load


def test_array_construction_with_numpy():
    import numpy as np
    from shapely import points, get_coordinates

    coords = np.array([[0.0, 0.0], [1.0, 1.0], [2.0, 2.0]])
    pts = points(coords)
    assert len(pts) == 3

    roundtrip = get_coordinates(pts)
    assert roundtrip.shape == (3, 2)
    assert roundtrip.dtype == np.float64
    np.testing.assert_allclose(roundtrip, coords)


def test_predicates_and_measures_with_geos():
    from shapely import Point, Polygon

    square = Polygon([[0, 0], [1, 0], [1, 1], [0, 1]])
    assert square.is_valid
    assert square.contains(Point(0.5, 0.5))
    assert not square.contains(Point(2.0, 2.0))
    assert square.area == pytest.approx(1.0)
    assert square.length == pytest.approx(4.0)
    assert Point(0, 0).distance(Point(3, 4)) == pytest.approx(5.0)


def test_boolean_ops_with_geos():
    from shapely import Polygon

    a = Polygon([[0, 0], [2, 0], [2, 2], [0, 2]])
    b = Polygon([[1, 1], [3, 1], [3, 3], [1, 3]])
    assert a.intersection(b).area == pytest.approx(1.0)
    assert a.union(b).area == pytest.approx(7.0)
    assert a.difference(b).area == pytest.approx(3.0)


def test_buffer_and_simplify_with_geos():
    from shapely import Point, LineString

    buf = Point(0, 0).buffer(1.0, quad_segs=64)
    assert buf.area == pytest.approx(3.14159, rel=1e-3)

    line = LineString([(0, 0), (0.01, 0.5), (0, 1)])
    simplified = line.simplify(tolerance=0.1)
    assert len(list(simplified.coords)) == 2


def test_wkt_roundtrip_with_geos():
    from shapely import from_wkt, to_wkt, Polygon

    original = Polygon([[0, 0], [1, 0], [1, 1], [0, 1]])
    wkt = to_wkt(original)
    assert "POLYGON" in wkt
    parsed = from_wkt(wkt)
    assert parsed.equals(original)
