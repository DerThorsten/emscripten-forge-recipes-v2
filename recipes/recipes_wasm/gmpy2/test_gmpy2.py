import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# gmpy2 is not imported at the top of this file: the first test has to be
# the first import, and it runs in a Python thread (threads flavor)


def work(n, precision=200):
    """Integers, rationals and floats of any size; returns plain data."""
    import math

    import gmpy2
    from gmpy2 import mpfr, mpq, mpz

    factorial = gmpy2.fac(n)
    harmonic = sum(mpq(1, k) for k in range(1, n + 1))
    # the context (precision) belongs to the thread
    with gmpy2.context(gmpy2.get_context(), precision=precision):
        pi = str(gmpy2.const_pi())
        root = str(gmpy2.sqrt(mpfr(2)))
    return (
        sum(int(digit) for digit in str(factorial)),
        factorial == math.factorial(n),
        int(gmpy2.fib(n)) == int(gmpy2.fib(n - 1)) + int(gmpy2.fib(n - 2)),
        int(gmpy2.next_prime(mpz(10) ** 20)),
        gmpy2.is_prime(mpz(2) ** 127 - 1) and not gmpy2.is_prime(mpz(2) ** 127 + 1),
        int(gmpy2.powmod(3, mpz(10) ** 18 + n, 10**9 + 7)) == pow(3, 10**18 + n, 10**9 + 7),
        (int(harmonic.numerator), int(harmonic.denominator)),
        int(gmpy2.isqrt(mpz(10) ** 40 + n)),
        int(gmpy2.gcd(factorial, mpz(2) ** 200)).bit_length() - 1,
        (pi[:42], root[:42]),
    )


def known_results():
    import gmpy2
    from gmpy2 import mpc, mpfr, mpq, mpz, sqrt

    assert mpz(99) * 43 == mpz(4257)
    assert mpq(3, 7) / 7 == mpq(3, 49)

    assert work(10) == (
        27,  # 10! = 3628800
        True,
        True,
        100000000000000000039,
        True,
        True,
        (7381, 2520),
        10**20,
        8,  # 2**8 divides 10!
        (
            "3.1415926535897932384626433832795028841971",
            "1.4142135623730950488016887242096980785696",
        ),
    )
    assert gmpy2.get_context().precision == 53  # unchanged outside

    gmpy2.get_context().allow_complex = True
    assert sqrt(mpfr(-2)) == mpc("0.0+1.4142135623730951j")
    gmpy2.get_context().allow_complex = False


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "gmpy2" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [200, 300, 400, 500]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_precision_belongs_to_the_thread():
    # two threads with different precisions at the same time
    import gmpy2

    def digits(precision):
        out = set()
        for _ in range(200):
            with gmpy2.context(gmpy2.get_context(), precision=precision):
                out.add(len(str(gmpy2.const_pi())))
        return out

    serial = [digits(100), digits(1000)]
    assert all(len(lengths) == 1 for lengths in serial) and serial[0] != serial[1]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(digits, [100, 1000])) == serial
    assert gmpy2.get_context().precision == 53


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(10)
    assert thread_pool.free() == thread_pool.size
