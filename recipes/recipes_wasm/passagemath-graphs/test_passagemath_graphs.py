def test_import_passagemath_graphs():
    import passagemath_graphs


def test_petersen_graph():
    from sage.all__sagemath_graphs import graphs

    g = graphs.PetersenGraph()
    assert g.order() == 10
    assert g.size() == 15
    assert g.is_connected()
    assert g.diameter() == 2
