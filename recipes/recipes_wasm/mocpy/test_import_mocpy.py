import sys
import threading

import pytest

# (mocpy and astropy are not imported here: the first test imports them in a
# thread)

# the part of the sky a cone of 2 degrees covers; a MOC of depth 8 has all
# cells the cone touches, so somewhat more
CONE = 3.05e-4


def cones(**n_threads):
    import astropy.units as u
    from astropy.coordinates import Latitude, Longitude
    from mocpy import MOC

    lon = [10, 50, 120, 200] * u.deg
    lat = [-30, 0, 20, 60] * u.deg
    radius = 2 * u.deg
    mocs = MOC.from_cones(lon, lat, radius=radius, max_depth=8, **n_threads)
    assert len(mocs) == 4
    for i, moc in enumerate(mocs):
        inside = moc.contains_lonlat(Longitude(lon), Latitude(lat))
        assert list(inside) == [j == i for j in range(4)]
        assert CONE < moc.sky_fraction < 1.5 * CONE
    union = mocs[0].union(*mocs[1:])
    for strategy in ("small_cones", "large_cones"):
        moc = MOC.from_cones(
            lon, lat, radius=radius, max_depth=8, union_strategy=strategy, **n_threads
        )
        assert moc.contains_lonlat(Longitude(lon), Latitude(lat)).all()
        assert moc.sky_fraction == pytest.approx(union.sky_fraction, rel=0.05)
    # sorts its ranges: in parallel where the crate uses rayon
    points = MOC.from_lonlat(Longitude(lon), Latitude(lat), max_norder=7)
    assert points.sky_fraction == pytest.approx(4 / (12 * 4**7))
    return True


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "mocpy" not in sys.modules
    import mocpy  # noqa: F401

    cones()
    # only this thread is taken
    assert thread_pool.free() == thread_pool.size - 1


def test_import_mocpy():
    from mocpy import MOC, TimeMOC, STMOC, SFMOC, FrequencyMOC  # noqa: F401


@pytest.mark.parametrize("n_threads", [None, 1, 2, 64])
def test_serial(n_threads, request):
    # (also without threads) mocpy runs on the calling thread here, in either
    # flavor: the binding and the crate `moc` have no rayon on wasm.
    # `n_threads` is taken and not used; more than there are is not an error.
    # (0.21.0 build 0 for wasm64 wanted rayon pools of 8 threads, or of one
    # per core.) When that changes this test has to say how many threads are
    # kept.
    cones(**({} if n_threads is None else {"n_threads": n_threads}))
    if sys._emscripten_info.pthreads:
        thread_pool = request.getfixturevalue("thread_pool")
        assert thread_pool.free() == thread_pool.size


@pytest.mark.threads
def test_python_threads(thread_pool):
    # every thread of the pool computes at the same time
    results = [None] * thread_pool.size
    all_started = threading.Barrier(thread_pool.size)

    def work(i):
        all_started.wait(120)
        results[i] = cones(n_threads=2)

    threads = [threading.Thread(target=work, args=(i,), daemon=True) for i in range(thread_pool.size)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(120)
    assert not any(thread.is_alive() for thread in threads), "deadlock"
    assert results == [True] * thread_pool.size
    assert thread_pool.free() == thread_pool.size
