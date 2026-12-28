import itertools


def test_import_passagemath_brial():
    import passagemath_brial


def test_boolean_polynomials():
    from sage.rings.polynomial.pbori.pbori import BooleanPolynomialRing

    ring = BooleanPolynomialRing(3, "x")
    x, y, z = ring.gens()
    # x^2 = x and 1 + 1 = 0
    assert x * x == x
    assert x + x == 0
    p = x * y + x * z + y * z
    assert x * p == x * y * z + x * y + x * z
    assert p.degree() == 2
    # the majority of three bits
    for a, b, c in itertools.product((0, 1), repeat=3):
        assert p(a, b, c) == (a + b + c >= 2)


def test_operations_have_their_own_cache_entry():
    # patch 0001 of libbrial: the operation that came second got the cached
    # result of the first
    from sage.rings.polynomial.pbori.pbori import BooleanPolynomialRing

    ring = BooleanPolynomialRing(4, "x")
    a, b, c, d = ring.gens()
    assert str(a * b) == "x0*x1"
    assert str(a + b) == "x0 + x1"
    assert str(c + d) == "x2 + x3"
    assert str(c * d) == "x2*x3"


def test_groebner_basis():
    from sage.rings.polynomial.pbori.pbori import BooleanPolynomialRing
    from sage.rings.polynomial.pbori.gbcore import groebner_basis

    ring = BooleanPolynomialRing(3, "x")
    x, y, z = ring.gens()
    # x and y are 1, one of y and z is 0
    basis = groebner_basis([x * y + 1, y * z])
    assert set(basis) == {x + 1, y + 1, z}
