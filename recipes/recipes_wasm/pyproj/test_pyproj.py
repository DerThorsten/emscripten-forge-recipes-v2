import math
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (pyproj is not imported here: the first test imports it in a thread)


def work(zone):
    """a new transformer (reads proj.db), 5000 points there and back,
    geodesic distances (lists: numpy is not a dependency of pyproj)"""
    from pyproj import Geod, Transformer

    utm = 32600 + zone
    forward = Transformer.from_crs(4326, utm, always_xy=True)
    back = Transformer.from_crs(utm, 4326, always_xy=True)
    lon = [zone * 6 - 186 + 6 * i / 4_999 for i in range(5_000)]
    lat = [-60 + 120 * i / 4_999 for i in range(5_000)]
    x, y = forward.transform(lon, lat)
    lon2, lat2 = back.transform(x, y)
    assert all(math.isclose(a, b, abs_tol=1e-8) for a, b in zip(lon2, lon))
    assert all(math.isclose(a, b, abs_tol=1e-8) for a, b in zip(lat2, lat))
    _, _, distance = Geod(ellps="WGS84").inv(lon[:-1], lat[:-1], lon[1:], lat[1:])
    return round(sum(x), 3), round(sum(y), 3), round(sum(distance), 3)


def known_results():
    from pyproj import CRS, Geod, Transformer

    assert CRS.from_epsg(4326).is_geographic
    x, y = Transformer.from_crs(4326, 3857, always_xy=True).transform(2.3522, 48.8566)
    assert math.isclose(x, 261848.15, rel_tol=1e-4)
    assert math.isclose(y, 6250566.72, rel_tol=1e-4)
    _, _, distance = Geod(ellps="WGS84").inv(-73.9857, 40.7484, 2.2945, 48.8584)
    assert math.isclose(distance, 5845209.47, rel_tol=1e-6)
    # the central meridian of UTM zone 32 (9 degrees east) is at x = 500000
    x, y = Transformer.from_crs(4326, 32632, always_xy=True).transform(9.0, 0.0)
    assert math.isclose(x, 500000.0, abs_tol=1e-6) and math.isclose(y, 0.0, abs_tol=1e-6)


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "pyproj" not in sys.modules
    known_results()


def test_known_results():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    zones = list(range(28, 36))
    expected = [work(zone) for zone in zones]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            assert list(pool.map(work, zones)) == expected


@pytest.mark.threads
def test_transformer_made_in_another_thread():
    # PROJ has one context per thread: pyproj makes the transformer again
    # in the thread that uses it
    from pyproj import Transformer

    transformer = Transformer.from_crs(4326, 3857, always_xy=True)
    with ThreadPoolExecutor(max_workers=1) as pool:
        x, y = pool.submit(transformer.transform, 2.3522, 48.8566).result()
    assert math.isclose(x, 261848.15, rel_tol=1e-4)
    assert math.isclose(y, 6250566.72, rel_tol=1e-4)


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(32)
    assert thread_pool.free() == thread_pool.size


def test_version():
    import pyproj
    assert pyproj.__proj_version__.startswith("9.")


def test_crs_from_epsg():
    from pyproj import CRS
    crs = CRS.from_epsg(4326)
    assert crs.is_geographic
    assert "WGS 84" in crs.name


def test_crs_from_wkt_roundtrip():
    from pyproj import CRS
    wkt = CRS.from_epsg(3857).to_wkt()
    assert CRS.from_wkt(wkt).to_epsg() == 3857


def test_transformer_wgs84_to_webmercator():
    from pyproj import Transformer
    t = Transformer.from_crs(4326, 3857, always_xy=True)
    x, y = t.transform(0.0, 0.0)
    assert abs(x) < 1e-6 and abs(y) < 1e-6
    x, y = t.transform(2.3522, 48.8566)
    assert math.isclose(x, 261848.15, rel_tol=1e-4)
    assert math.isclose(y, 6250566.72, rel_tol=1e-4)


def test_transformer_roundtrip():
    from pyproj import Transformer
    fwd = Transformer.from_crs(4326, 3857, always_xy=True)
    back = Transformer.from_crs(3857, 4326, always_xy=True)
    lon, lat = -122.4194, 37.7749
    x, y = fwd.transform(lon, lat)
    lon2, lat2 = back.transform(x, y)
    assert math.isclose(lon, lon2, abs_tol=1e-9)
    assert math.isclose(lat, lat2, abs_tol=1e-9)


def test_geod_wgs84_distance():
    from pyproj import Geod
    g = Geod(ellps="WGS84")
    _, _, dist = g.inv(-73.9857, 40.7484, 2.2945, 48.8584)
    assert math.isclose(dist, 5845209.47, rel_tol=1e-6)


def test_database_query():
    from pyproj.database import query_crs_info
    infos = query_crs_info(auth_name="EPSG", pj_types=["GEOGRAPHIC_2D_CRS"])
    codes = {info.code for info in infos}
    assert "4326" in codes


def test_list_enums():
    from pyproj.enums import ProjVersion, WktVersion
    assert ProjVersion.PROJ_5.value
    assert WktVersion.WKT2_2019.value
