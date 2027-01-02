def test_import_passagemath_singular():
    import passagemath_singular


def test_polynomials_with_libsingular():
    from sage.rings.polynomial.multi_polynomial_libsingular import (
        MPolynomialRing_libsingular,
    )
    from sage.rings.polynomial.polynomial_ring_constructor import PolynomialRing
    from sage.rings.rational_field import QQ

    R = PolynomialRing(QQ, "x,y")
    assert isinstance(R, MPolynomialRing_libsingular)
    x, y = R.gens()
    assert (x + y) ** 2 == x**2 + 2 * x * y + y**2
    assert (x**2 - y**2) // (x - y) == x + y
    assert (x**3 * y + 1).degree() == 4
    assert (x**2 - y**2).gcd(x**2 + 2 * x * y + y**2) == x + y


def test_groebner_basis():
    from sage.rings.polynomial.polynomial_ring_constructor import PolynomialRing
    from sage.rings.rational_field import QQ

    R = PolynomialRing(QQ, "x,y")
    x, y = R.gens()
    # x = y and x*y = 1: y^2 = 1
    # With the library in the module: the default algorithm starts the
    # program Singular as a process, which a browser cannot do.
    basis = R.ideal([x * y - 1, x - y]).groebner_basis("libsingular:std")
    assert set(basis) == {y**2 - 1, x - y}
