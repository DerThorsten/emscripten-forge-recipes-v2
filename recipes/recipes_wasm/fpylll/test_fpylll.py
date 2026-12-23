def test_lll():
    from fpylll import LLL, IntegerMatrix

    A = IntegerMatrix.from_matrix([[1, 0, 0], [0, 1, 0], [1, 1, 10]])
    LLL.reduction(A)
    assert LLL.is_reduced(A)
    assert sorted(abs(A[i, i]) for i in range(3)) == [1, 1, 10]
