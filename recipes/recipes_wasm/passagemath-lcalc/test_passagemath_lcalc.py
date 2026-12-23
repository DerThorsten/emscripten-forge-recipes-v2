def test_import_passagemath_lcalc():
    import passagemath_lcalc


def test_zeta_zero():
    from sage.libs.lcalc.lcalc_Lfunction import Lfunction_Zeta

    # the first zero of the Riemann zeta function is at 1/2 + 14.1347...i
    zeros = Lfunction_Zeta().find_zeros_via_N(1)
    assert abs(float(zeros[0]) - 14.134725) < 1e-4
