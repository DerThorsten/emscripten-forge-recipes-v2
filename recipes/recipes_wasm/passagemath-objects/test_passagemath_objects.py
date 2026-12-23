import gc


def test_import_passagemath_objects():
    import passagemath_objects


def test_categories():
    import sage.all__sagemath_objects
    from sage.categories.objects import Objects
    from sage.categories.sets_cat import Sets

    assert Sets().is_subcategory(Objects())
    assert not Objects().is_subcategory(Sets())


class Thing:
    pass


def test_weak_value_dictionary():
    # sage.misc.weak_dict reads its weak references in C
    # (PyWeakref_GetObject, which Python 3.15 no longer has)
    import sage.all__sagemath_objects
    from sage.misc.weak_dict import WeakValueDictionary

    values = [Thing() for _ in range(100)]
    D = WeakValueDictionary(enumerate(values))
    assert len(D) == 100
    assert D[7] is values[7]
    assert D.get(8) is values[8]
    assert 9 in D
    assert sorted(D.keys()) == list(range(100))
    assert all(v is values[k] for k, v in D.items())
    assert D.setdefault(3, Thing()) is values[3]
    assert D.pop(4) is values[4]
    del values[50:]
    gc.collect()
    assert len(D) == 49
    assert 60 not in D
    assert D.get(60) is None
    assert sorted(D.keys()) == [k for k in range(50) if k != 4]
    # a value that dies while the dictionary is iterated over
    for k in D:
        values[k] = None
    gc.collect()
    assert len(D) == 0


def test_mono_and_triple_dict():
    # the coercion caches: weak keys, read with PyWeakref_GET_OBJECT
    import sage.all__sagemath_objects
    from sage.structure.coerce_dict import MonoDict, TripleDict

    keys = [Thing() for _ in range(100)]
    M = MonoDict()
    T = TripleDict()
    W = MonoDict(weak_values=True)
    for i, k in enumerate(keys):
        M[k] = i
        T[k, keys[0], None] = i
        W[i] = k
    assert len(M) == 100 and len(T) == 100 and len(W) == 100
    assert M[keys[5]] == 5
    assert T[keys[5], keys[0], None] == 5
    assert W[5] is keys[5]
    assert keys[6] in M and (keys[6], keys[0], None) in T
    assert {k1 for (k1, k2, k3), v in T.items()} == set(keys)
    assert sorted(v for k, v in M.items()) == list(range(100))
    assert all(W[k] is v for k, v in W.items())
    del k
    del keys[10:]
    gc.collect()
    assert len(M) == 10 and len(T) == 10 and len(W) == 10
    assert sorted(v for k, v in M.items()) == list(range(10))
    assert 50 not in W
    del keys[:]
    gc.collect()
    assert len(M) == 0 and len(T) == 0 and len(W) == 0


def test_atexit_handlers():
    # sage.cpython.atexit reads the interpreter state
    import atexit
    from sage.cpython.atexit import restore_atexit, _get_exithandlers

    calls = []
    with restore_atexit(clear=True):
        atexit.register(calls.append, 1)
        assert [h[1] for h in _get_exithandlers()] == [(1,)]
        with restore_atexit(run=True):
            atexit.register(calls.append, 2)
        assert calls == [2]
        assert [h[1] for h in _get_exithandlers()] == [(1,)]
