import sys
import threading

import numpy as np
import pytest

# (cdshealpix is not imported here: the first test imports it in a thread)

DEPTH = 6
IPIX = np.arange(12 * 4**DEPTH, dtype=np.uint64)


def round_trip(**num_threads):
    import cdshealpix
    from cdshealpix.nested import healpix_to_lonlat, lonlat_to_healpix, neighbours

    lon, lat = healpix_to_lonlat(IPIX, DEPTH, **num_threads)
    np.testing.assert_array_equal(lonlat_to_healpix(lon, lat, DEPTH, **num_threads), IPIX)
    ring = cdshealpix.to_ring(IPIX, DEPTH, **num_threads)
    assert sorted(ring) == list(IPIX)
    np.testing.assert_array_equal(cdshealpix.from_ring(ring, DEPTH, **num_threads), IPIX)
    assert neighbours(IPIX[:100], DEPTH, **num_threads).shape == (100, 9)
    return True


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "cdshealpix" not in sys.modules
    import cdshealpix  # noqa: F401

    round_trip()
    # only this thread is taken
    assert thread_pool.free() == thread_pool.size - 1


def test_import_cdshealpix():
    from cdshealpix.nested import healpix  # noqa: F401


def test_known_value():
    from cdshealpix.nested import healpix_to_lonlat

    # the centre of the first base cell
    lon, lat = healpix_to_lonlat(np.array([0], dtype=np.uint64), 0)
    np.testing.assert_allclose(lon.deg, [45])
    np.testing.assert_allclose(lat.deg, [np.degrees(np.arcsin(2 / 3))])


@pytest.mark.parametrize("num_threads", [None, 1, 2, 64])
def test_serial(num_threads, request):
    # (also without threads) cdshealpix runs on the calling thread here, in
    # either flavor: the crate has no rayon on wasm. `num_threads` is taken
    # and not used; more than there are is not an error. (0.9.0 build 0 for
    # wasm64 wanted a rayon pool with one thread per core in every call.)
    # When that changes this test has to say how many threads are kept.
    round_trip(**({} if num_threads is None else {"num_threads": num_threads}))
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
        results[i] = round_trip(num_threads=2)

    threads = [threading.Thread(target=work, args=(i,), daemon=True) for i in range(thread_pool.size)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(120)
    assert not any(thread.is_alive() for thread in threads), "deadlock"
    assert results == [True] * thread_pool.size
    assert thread_pool.free() == thread_pool.size
