def test_primecountpy():
    from primecountpy.primecount import nth_prime, prime_pi

    assert prime_pi(100) == 25
    assert prime_pi(10**6) == 78498
    assert nth_prime(100) == 541
