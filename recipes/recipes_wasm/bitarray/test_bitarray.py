import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# bitarray is not imported at the top of this file: the first test has to be
# the first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Sieve of Eratosthenes up to n and some conversions; returns plain data."""
    from bitarray import bitarray
    from bitarray.util import ba2hex, ba2int, count_n, hex2ba, int2ba

    sieve = bitarray(n)
    sieve.setall(1)
    sieve[:2] = 0
    for i in range(2, int(n**0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = 0
    twins = sieve & (sieve << 2)
    again = bitarray()
    again.frombytes(sieve.tobytes())
    del again[n:]
    number = ba2int(sieve[:200])
    return (
        sieve.count(),
        twins.count(),
        count_n(sieve, 1000) - 1,  # the 1000th prime
        sieve.find(bitarray("101000101")),
        again == sieve,
        hex2ba(ba2hex(sieve[:64])) == sieve[:64],
        int2ba(number, length=200) == sieve[:200],
    )


def known_results():
    # 5 is the first prime quadruplet (5, 7, 11, 13)
    assert work(100_000) == (9592, 1224, 7919, 5, True, True, True)


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "bitarray" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [50_000, 100_000, 150_000, 200_000]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(10_000)
    assert thread_pool.free() == thread_pool.size


def test_bitarray():
    # the test suite of bitarray itself
    import bitarray

    assert bitarray.test().wasSuccessful()
