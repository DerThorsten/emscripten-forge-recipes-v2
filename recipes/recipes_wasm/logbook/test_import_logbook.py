def test_import_logbook():
    import logbook


def test_speedups_compiled():
    # the Cython extension, not the pure-Python fallback
    # (from the package's tests/test_speedups.py)
    from logbook._speedups import group_reflected_property

    class Group:
        foo = "group"

    class A:
        foo = group_reflected_property("foo", "default")

        def __init__(self, group=None):
            self.group = group

    a = A()
    assert a.foo == "default"
    a.group = Group()
    assert a.foo == "group"
    a.foo = "set"
    assert a.foo == "set"
    del a.foo
    assert a.foo == "group"


def test_log_to_test_handler():
    import logbook

    handler = logbook.TestHandler()
    log = logbook.Logger("wasm")
    with handler.applicationbound():
        log.warning("hello {}", "world")
        log.debug("details")
    assert handler.has_warning("hello world")
    assert handler.has_debug("details")
