import threading

import pytest


def test_import_passagemath_libecm():
    import passagemath_libecm


def test_ecmfactor():
    from sage.libs.libecm import ecmfactor

    found, factor, sigma = ecmfactor(2**128 + 1, 1000, sigma=227140902)
    assert found
    assert factor == 5704689200685129054721
    assert sigma == 227140902


def test_no_factor():
    from sage.libs.libecm import ecmfactor

    # a prime
    assert ecmfactor(2**127 - 1, 1000, sigma=227140902) == (False, None)
    with pytest.raises(ValueError):
        ecmfactor(1, 100)


# (the import itself has to be in the main thread, on every platform: cysignals
# sets a signal handler, which Python only allows there)
@pytest.mark.threads
def test_in_a_thread():
    from sage.libs.libecm import ecmfactor

    results = []
    thread = threading.Thread(
        target=lambda: results.append(ecmfactor(2**128 + 1, 1000, sigma=227140902))
    )
    thread.start()
    thread.join()
    assert results[0][1] == 5704689200685129054721
