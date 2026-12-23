def test_import_passagemath_objects():
    import passagemath_objects


def test_categories():
    import sage.all__sagemath_objects
    from sage.categories.objects import Objects
    from sage.categories.sets_cat import Sets

    assert Sets().is_subcategory(Objects())
    assert not Objects().is_subcategory(Sets())
