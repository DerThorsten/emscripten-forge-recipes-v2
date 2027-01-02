import threading

import pytest


def test_import_passagemath_pari():
    import passagemath_pari


def test_pari_computes():
    # starting PARI allocates its stack (pari is built with --disable-mmap
    # for that); the objects are made in one extension module and used in
    # others, which only works when all of them use one PARI (libpari.so)
    from sage.libs.pari import pari

    assert int(pari("nextprime(10^9)")) == 1000000007
    assert int(pari("znorder(Mod(2, 101))")) == 100
    assert str(pari("factor(2^32 + 1)")) == "[641, 1; 6700417, 1]"
    assert int(pari("polcyclo(12)").poldegree()) == 4


# (the import itself has to be in the main thread: cysignals sets a signal
# handler, which Python only allows there)
@pytest.mark.threads
def test_in_a_thread():
    from sage.libs.pari import pari

    results = []
    thread = threading.Thread(
        target=lambda: results.append(int(pari("nextprime(10^9)")))
    )
    thread.start()
    thread.join()
    assert results == [1000000007]
