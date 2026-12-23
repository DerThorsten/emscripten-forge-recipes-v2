import gc


def test_import_passagemath_modules():
    import passagemath_modules


def test_matrices_and_vectors():
    from sage.all__sagemath_modules import ZZ, QQ, matrix, vector

    M = matrix(QQ, 3, 3, [2, 1, 0, 1, 3, 1, 0, 1, 4])
    assert M.det() == 18
    assert M * M.inverse() == matrix.identity(QQ, 3)
    v = vector(QQ, [1, 2, 3])
    assert M * v == vector(QQ, [4, 10, 14])
    assert M.solve_right(M * v) == v
    assert M.rank() == 3
    N = matrix(ZZ, 2, 3, [1, 2, 3, 4, 5, 6])
    assert N * N.transpose() == matrix(ZZ, 2, 2, [14, 32, 32, 77])
    assert (N.change_ring(QQ) / 2).parent().base_ring() is QQ


def test_vector_spaces_and_real_fields():
    from sage.all__sagemath_modules import QQ, RR, RDF, RealField, ComplexField

    V = QQ**3
    W = V.span([[1, 1, 0], [0, 1, 1], [1, 2, 1]])
    assert W.dimension() == 2
    assert V([1, 0, -1]) in W
    assert abs(RR(2).sqrt() ** 2 - 2) < 1e-12
    assert abs(RDF(2).sqrt() ** 2 - 2) < 1e-12
    # real and complex fields are kept in caches of weak references
    for _ in range(3):
        R = RealField(200)
        C = ComplexField(200)
        assert RealField(200) is R and ComplexField(200) is C
        assert abs(C(0, 1) ** 2 + 1) < R(2) ** -190
        del R, C
        gc.collect()
