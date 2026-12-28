import numpy as np
import pytest


def area(points, triangles):
    a, b, c = (points[triangles[:, i]] for i in range(3))
    ab, ac = b - a, c - a
    return 0.5 * np.abs(ab[:, 0] * ac[:, 1] - ab[:, 1] * ac[:, 0]).sum()


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    import mapbox_earcut as earcut

    square = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], dtype=np.float64)
    assert len(earcut.triangulate_float64(square, np.array([4]))) == 6


@pytest.mark.parametrize("dtype", ["float32", "float64", "int32", "int64"])
def test_triangle(dtype):
    import mapbox_earcut as earcut

    verts = np.array([[0, 0], [1, 0], [1, 1]], dtype=dtype)
    result = getattr(earcut, f"triangulate_{dtype}")(verts, np.array([3]))
    assert result.dtype == np.uint32
    assert np.array_equal(result, np.array([1, 2, 0]))


def test_polygon_with_hole():
    import mapbox_earcut as earcut

    # a circle with a square hole
    angle = np.linspace(0, 2 * np.pi, 100, endpoint=False)
    circle = 10 * np.stack([np.cos(angle), np.sin(angle)], axis=1)
    hole = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], dtype=np.float64)
    points = np.concatenate([circle, hole])
    triangles = earcut.triangulate_float64(points, np.array([100, 104])).reshape(-1, 3)
    # vertices + 2 * holes - 2
    assert len(triangles) == 104
    expected = 0.5 * 100 * 10**2 * np.sin(2 * np.pi / 100) - 4
    assert area(points, triangles) == pytest.approx(expected)


def test_error():
    import mapbox_earcut as earcut

    verts = np.array([[0, 0], [1, 0], [1, 1]], dtype=np.float32)
    with pytest.raises(ValueError, match="must be equal to the number of vertices"):
        earcut.triangulate_float32(verts, np.array([5]))
