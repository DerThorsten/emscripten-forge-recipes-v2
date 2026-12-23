def test_hilbert_basis():
    import PyNormaliz

    # the cone spanned by (1,0) and (1,2) needs (1,1) as a third generator
    cone = PyNormaliz.Cone(cone=[[1, 0], [1, 2]])
    assert sorted(cone.HilbertBasis()) == [[1, 0], [1, 1], [1, 2]]
