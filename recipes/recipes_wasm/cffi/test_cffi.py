import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (cffi is not imported here: the first test imports it in a thread)

DECLARATIONS = """
int asprintf(char** buf, const char *format, ...);   // copy-pasted from the man page
size_t strlen(const char *s);
void free(void *p);
void qsort(void *base, size_t nmemb, size_t size, int (*compar)(const void *, const void *));
typedef struct { int x; double y; char name[8]; } item_t;
"""


def library():
    from cffi import FFI

    ffi = FFI()
    ffi.cdef(DECLARATIONS)
    return ffi, ffi.dlopen(None)  # loads the entire C namespace


def comparison(ffi):
    @ffi.callback("int(const void *, const void *)")
    def compare(a, b):
        x, y = ffi.cast("int *", a)[0], ffi.cast("int *", b)[0]
        return (x > y) - (x < y)

    return compare


def work(number, ffi=None, C=None, compare=None):
    """variadic call, structs, and qsort with a Python callback; with its own
    FFI object, or with one made by another thread"""
    if ffi is None:
        ffi, C = library()
    compare = compare or comparison(ffi)
    buf = ffi.new("char**")
    # (the int before the pointer: see test_variadic_int_after_double)
    length = C.asprintf(buf, b"%d hello %s", ffi.cast("int", number), ffi.new("char[]", b"world"))
    text = ffi.string(buf[0]).decode()
    assert C.strlen(buf[0]) == length
    C.free(buf[0])
    items = ffi.new("item_t[]", [{"x": i, "y": i / 2, "name": b"item"} for i in range(number)])
    total = sum(item.x * item.y for item in items)
    values = ffi.new("int[]", [(i * 7919) % 1000 for i in range(500 + number)])
    C.qsort(values, len(values), ffi.sizeof("int"), compare)
    return text, total, ffi.sizeof("item_t"), list(values)


def check(result, number):
    text, total, size, values = result
    assert text == f"{number} hello world"
    assert total == sum(i * i / 2 for i in range(number))
    assert size == 24
    assert values == sorted((i * 7919) % 1000 for i in range(500 + number))


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "cffi" not in sys.modules and "_cffi_backend" not in sys.modules
    check(work(10), 10)


def test_cffi():
    check(work(10), 10)


def variadic(format, *arguments):
    ffi, C = library()
    buf = ffi.new("char**")
    C.asprintf(buf, format, *arguments)
    text = ffi.string(buf[0]).decode()
    C.free(buf[0])
    return text


def test_variadic():
    from cffi import FFI

    ffi = FFI()
    a, b = ffi.new("char[]", b"a"), ffi.new("char[]", b"b")
    ten, twenty = ffi.cast("int", 10), ffi.cast("int", 20)
    assert variadic(b"%d", ten) == "10"
    assert variadic(b"%d %d %d", ten, twenty, ten) == "10 20 10"
    assert variadic(b"%d %s", ten, a) == "10 a"
    assert variadic(b"%s %s", a, b) == "a b"
    assert variadic(b"%s %ld", a, ffi.cast("long", 10)) == "a 10"
    assert variadic(b"%s %.1f", a, ffi.cast("double", 1.5)) == "a 1.5"
    assert variadic(b"%s %d %d", a, ten, twenty) == "a 10 20"


# Known limit (KNOWN_ISSUES.md, "A variadic call through libffi"): a 32-bit
# variadic argument that is the last one and follows a 64-bit one (a double;
# on wasm64 also a pointer or a long) arrives as garbage. Both platforms, both
# flavors, ctypes too. strict: the test fails when this starts to work.
@pytest.mark.xfail(reason="variadic int after a 64-bit argument arrives as garbage", strict=True)
def test_variadic_int_after_double():
    from cffi import FFI

    ffi = FFI()
    assert variadic(b"%.1f %d", ffi.cast("double", 1.5), ffi.cast("int", 20)) == "1.5 20"


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    numbers = list(range(5, 45, 5))
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            for number, result in zip(numbers, pool.map(work, numbers)):
                check(result, number)


@pytest.mark.threads
def test_library_of_another_thread():
    # the FFI object and the library handle of the main thread, used in
    # another thread; the callback is made by the thread that calls it
    ffi, C = library()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for number, result in zip(range(8), pool.map(lambda number: work(number, ffi, C), range(8))):
            check(result, number)


# Known limit (KNOWN_ISSUES.md, "A ctypes or cffi callback only works in the
# thread that made it"): this ends the runtime with "table index is out of
# bounds", which no test can catch (probably: libffi adds the function for a
# callback to the table of the thread that makes it only). Take the skip away
# to see it.
@pytest.mark.skip(reason="a callback called in another thread than the one that made it ends the runtime")
@pytest.mark.threads
def test_callback_of_another_thread():
    # a callback made on the main thread, called by C code in another thread
    ffi, C = library()
    compare = comparison(ffi)
    check(work(10, ffi, C, compare), 10)
    with ThreadPoolExecutor(max_workers=1) as pool:
        check(pool.submit(work, 10, ffi, C, compare).result(), 10)


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(10)
    assert thread_pool.free() == thread_pool.size
