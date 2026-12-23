def test_import_passagemath_categories():
    import passagemath_categories


def test_integers_and_rationals():
    from sage.all__sagemath_categories import ZZ, QQ, factorial

    assert ZZ(2) ** 100 == 1267650600228229401496703205376
    assert QQ(1) / 3 + QQ(1) / 6 == QQ(1) / 2
    assert factorial(20) == 2432902008176640000
