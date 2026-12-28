import threading

import pytest


@pytest.fixture
def primecount():
    from primecountpy import primecount

    return primecount


# (the import itself has to be in the main thread, on every platform: cysignals
# sets a signal handler, which Python only allows there)
@pytest.mark.threads
def test_in_a_thread(primecount):
    results = []
    thread = threading.Thread(target=lambda: results.append(primecount.prime_pi(10**12)))
    thread.start()
    thread.join()
    assert results == [37607912018]


def test_prime_pi(primecount):
    assert primecount.prime_pi(1000) == 168
    assert primecount.prime_pi(10**6) == 78498


def test_prime_pi_above_32_bit(primecount):
    assert primecount.prime_pi(10**10) == 455052511
    # the result does not fit into 32 bits either
    assert primecount.prime_pi(10**12) == 37607912018


def test_prime_pi_128(primecount):
    assert primecount.prime_pi_128(1000) == 168
    assert primecount.prime_pi_128(10**10) == 455052511
    assert primecount.prime_pi_128(10**12) == 37607912018


def test_nth_prime(primecount):
    assert primecount.nth_prime(168) == 997
    assert primecount.nth_prime(78498) == 999983
    # above 2^32
    assert primecount.nth_prime(455052511) == 9999999967
    with pytest.raises(ValueError):
        primecount.nth_prime(0)


def test_phi(primecount):
    assert primecount.phi(1000, 3) == 266
    assert primecount.phi(2**30, 100) == 95446716
    # 10**10 // 2, minus the odd multiples of 3
    assert primecount.phi(10**10, 2) == 3333333333


# primecount computes with one thread per core, the calling one included, and
# keeps those it started
@pytest.mark.threads
def test_keeps_a_thread_per_other_core(primecount, thread_pool):
    assert primecount.prime_pi(10**12) == 37607912018
    assert thread_pool.free() == thread_pool.size - (thread_pool.cores - 1)
