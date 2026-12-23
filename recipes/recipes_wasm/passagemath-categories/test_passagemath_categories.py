import gc


def test_import_passagemath_categories():
    import passagemath_categories


def test_integers_and_rationals():
    from sage.all__sagemath_categories import ZZ, QQ, factorial

    assert ZZ(2) ** 100 == 1267650600228229401496703205376
    assert QQ(1) / 3 + QQ(1) / 6 == QQ(1) / 2
    assert factorial(20) == 2432902008176640000


def test_python_integers():
    # sage.libs.gmp.pylong reads and writes the digits of a Python int
    from sage.all__sagemath_categories import ZZ

    for n in [0, 1, -1, 2**30, -(2**30), 2**200 + 12345, -(3**150)]:
        assert int(ZZ(n)) == n
        assert ZZ(n) == n
        assert hash(ZZ(n)) == hash(n)
        assert str(ZZ(n)) == str(n)


def test_coercion_maps():
    # the coercion model keeps the maps between two parents behind weak
    # references (sage.structure.coerce, coerce_dict)
    from sage.all__sagemath_categories import ZZ, QQ
    from sage.structure.element import get_coercion_model

    cm = get_coercion_model()
    for _ in range(3):
        to_qq, none = cm.coercion_maps(ZZ, QQ)
        assert none is None
        assert to_qq(ZZ(3)) == QQ(3)
        assert cm.common_parent(ZZ, QQ) is QQ
        assert (ZZ(1) + QQ(1) / 2).parent() is QQ
        assert (2 + QQ(1) / 2) == QQ(5) / 2
        del to_qq
        gc.collect()
    assert QQ.has_coerce_map_from(ZZ)
    assert not ZZ.has_coerce_map_from(QQ)
