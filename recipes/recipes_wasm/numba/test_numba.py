import linecache
import os
import sys

import numpy as np
import pytest


def require_global_nrt():
    import ctypes

    # pytester also exercises eager-preload modes which load CPython extensions
    # with RTLD_LOCAL before Numba can request RTLD_GLOBAL.
    try:
        getattr(ctypes.CDLL(None), "NRT_adapt_ndarray_from_python")
    except AttributeError:
        pytest.skip("pytester eagerly preloaded Numba's NRT extension locally")


def require_global_helperlib():
    import ctypes

    # Object-mode code calls _helperlib functions (e.g. numba_py_type), which
    # are only visible to JIT modules when the extension was loaded globally.
    try:
        getattr(ctypes.CDLL(None), "numba_py_type")
    except AttributeError:
        pytest.skip("pytester eagerly preloaded Numba's helperlib locally")


def parallel_functions():
    import numba
    from numba import njit, prange

    @njit(parallel=True)
    def sum_squares(values):
        total = 0.0
        for i in prange(values.size):
            total += values[i] * values[i]
        return total

    @njit(parallel=True)
    def thread_ids(n):
        ids = np.zeros(n, dtype=np.int64)
        for i in prange(n):
            ids[i] = numba.get_thread_id()
        return ids

    return sum_squares, thread_ids


def numba_threads(thread_pool):
    """numba starts a thread per core at the first parallel call and keeps
    them"""
    return thread_pool.cores


VALUES = np.arange(100000.0)


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    assert "numba" not in sys.modules
    import numba
    from numba import njit

    # scipy is installed: numba imports scipy.linalg while it compiles
    assert ("scipy.linalg" in sys.modules) is False

    @njit
    def scalar_add(a, b):
        return a + b

    assert scalar_add(1.0, 2.5) == 3.5
    assert ("scipy.linalg" in sys.modules) is True
    # the import and the compiler keep no thread: only this one is taken
    assert thread_pool.free() == thread_pool.size - 1
    require_global_nrt()
    # the first parallel call
    sum_squares, thread_ids = parallel_functions()
    np.testing.assert_allclose(sum_squares(VALUES), np.sum(VALUES * VALUES))
    assert len(set(thread_ids(100000))) == numba.get_num_threads() == thread_pool.cores
    assert thread_pool.free() == thread_pool.size - 1 - numba_threads(thread_pool)


def test_import_numba():
    import numba

    assert numba.__version__


def test_scalar_jit():
    from numba import njit

    @njit
    def scalar_add(a, b):
        return a + b

    assert scalar_add(1.0, 2.5) == 3.5


def test_array_jit_and_specialization_cache():
    from numba import njit

    require_global_nrt()

    @njit
    def vector_add(a, b):
        out = np.empty_like(a)
        for i in range(len(a)):
            out[i] = a[i] + b[i]
        return out

    a = np.array([1.0, 2.0, 3.0], dtype=np.float64)
    b = np.array([4.0, 5.0, 6.0], dtype=np.float64)

    np.testing.assert_array_equal(vector_add(a, b), [5.0, 7.0, 9.0])
    assert len(vector_add.signatures) == 1

    # Second call must reuse the existing specialization.
    np.testing.assert_array_equal(vector_add(a, b), [5.0, 7.0, 9.0])
    assert len(vector_add.signatures) == 1


def test_tuple_item_with_another_type_in_locals():
    # ("Storing i64 to ptr of i32" on wasm64)
    import numba

    require_global_nrt()

    @numba.njit(locals={"narrow": numba.int32, "wide": numba.int64})
    def count(matrix):
        total = 0
        for i in range(matrix.shape[0]):
            narrow = matrix.shape[1]
            wide = matrix.shape[1]
            total += narrow + wide
        return total

    assert count(np.zeros((3, 5))) == 30


def test_array_slice_assignment_on_wasm32():
    from numba import njit

    require_global_nrt()

    @njit
    def initialize_first_row(result, initial):
        result[0, :] = initial
        return result

    initial = np.array([2, 1, 0, 2], dtype=np.int32)
    result = initialize_first_row(np.zeros((3, 4), dtype=np.int32), initial)

    np.testing.assert_array_equal(result[0], initial)
    np.testing.assert_array_equal(result[1:], 0)

    with pytest.raises(ValueError, match="cannot assign slice of shape"):
        initialize_first_row(result, initial[:-1])


def test_persistent_wasm_object_cache(tmp_path, monkeypatch):
    import numba
    from numba import njit

    require_global_nrt()
    monkeypatch.setattr(numba.config, "CACHE_DIR", str(tmp_path))

    def cached_vector_add_impl(a, b):
        out = np.empty_like(a)
        for i in range(a.size):
            out[i] = a[i] + b[i]
        return out

    a = np.array([1.0, 2.0, 3.0])
    b = np.array([4.0, 5.0, 6.0])

    first = njit(cache=True)(cached_vector_add_impl)
    np.testing.assert_array_equal(first(a, b), [5.0, 7.0, 9.0])

    # WASM loads Numba helpers as independent side modules.  Every cached
    # dependency must therefore carry reusable WASM object bytes, not only
    # LLVM bitcode that would need to be emitted again after a reload.
    compile_result = next(iter(first.overloads.values()))
    library_state = compile_result.library.serialize_using_object_code()
    assert len(library_state) == 4
    dependencies = library_state[3]
    assert dependencies
    assert all(kind == "object" for _, kind, _ in dependencies)
    assert all(data[0].startswith(b"\x00asm") for _, _, data in dependencies)

    assert list(tmp_path.rglob("*.nbi"))
    assert list(tmp_path.rglob("*.nbc"))

    second = njit(cache=True)(cached_vector_add_impl)
    np.testing.assert_array_equal(second(a, b), [5.0, 7.0, 9.0])
    assert sum(second.stats.cache_hits.values()) == 1


def test_xeus_notebook_cell_persistent_cache(tmp_path, monkeypatch):
    import numba

    monkeypatch.setattr(numba.config, "CACHE_DIR", str(tmp_path))
    source = (
        "from numba import njit\n"
        "@njit(cache=True)\n"
        "def go_fast(value):\n"
        "    return value + 1\n"
    )
    first_filename = "/tmp/xpython_42/3774261467.py"
    second_filename = "/tmp/xpython_99/3774261467.py"
    linecache.cache[first_filename] = (
        len(source),
        None,
        source.splitlines(keepends=True),
        first_filename,
    )

    try:
        namespace = {"__name__": "__main__"}
        exec(compile(source, first_filename, "exec"), namespace)
        go_fast = namespace["go_fast"]

        assert go_fast(41) == 42
        assert list(tmp_path.rglob("*.nbi"))
        assert list(tmp_path.rglob("*.nbc"))

        # A fresh Xeus kernel has a different PID directory, but the cell's
        # content-addressed basename remains stable.  Recreating the function
        # through that second path must load the specialization from disk.
        linecache.cache[second_filename] = (
            len(source),
            None,
            source.splitlines(keepends=True),
            second_filename,
        )
        second_namespace = {"__name__": "__main__"}
        exec(compile(source, second_filename, "exec"), second_namespace)
        second_go_fast = second_namespace["go_fast"]

        assert second_go_fast(41) == 42
        assert sum(second_go_fast.stats.cache_hits.values()) == 1
    finally:
        linecache.cache.pop(first_filename, None)
        linecache.cache.pop(second_filename, None)


def test_wasm_cache_source_stamp_ignores_unstable_mtime(tmp_path):
    from numba.core import caching

    source = tmp_path / "cached_module.py"
    source.write_text("value = 1\n")
    locator = caching.UserProvidedCacheLocator.__new__(
        caching.UserProvidedCacheLocator
    )
    locator._py_file = str(source)

    first_stamp = locator.get_source_stamp()
    stat = source.stat()
    os.utime(source, (stat.st_atime, stat.st_mtime + 60))

    # JupyterLite reconstructs unchanged packaged sources with new mtimes.
    assert locator.get_source_stamp() == first_stamp

    # A real source change must still invalidate the compiled cache.
    source.write_text("value = 2\n")
    os.utime(source, (stat.st_atime, stat.st_mtime + 60))
    assert locator.get_source_stamp() != first_stamp


def test_wasm_zip_cache_source_stamp_detects_same_stat_change(tmp_path):
    from zipfile import ZipFile
    from numba.core import caching

    archive = tmp_path / "module.zip"
    with ZipFile(archive, "w") as zf:
        zf.writestr("module.py", "value = 1\n")
    locator = caching.ZipCacheLocator.__new__(caching.ZipCacheLocator)
    locator._zip_path = str(archive)
    locator._internal_path = "module.py"
    first_stamp = locator.get_source_stamp()
    stat = archive.stat()
    with ZipFile(archive, "w") as zf:
        zf.writestr("module.py", "value = 2\n")
    os.utime(archive, (stat.st_atime, stat.st_mtime))
    assert archive.stat().st_size == stat.st_size
    assert locator.get_source_stamp() != first_stamp


def test_wasm_simd_autovectorization():
    from numba import njit

    require_global_nrt()

    @njit(fastmath=True)
    def add_one_inplace(values):
        for i in range(values.size):
            values[i] += np.float32(1.0)

    values = np.arange(1024, dtype=np.float32)
    expected = values + np.float32(1.0)
    add_one_inplace(values)

    np.testing.assert_array_equal(values, expected)
    assembly = add_one_inplace.inspect_asm(add_one_inplace.signatures[0])
    assert "f32x4.add" in assembly
    assert '"simd128"' in assembly


def test_parallel_guvectorize():
    # without threads this falls back to the serial cpu target
    from numba import guvectorize

    require_global_nrt()

    @guvectorize(
        ["void(float64[:], float64[:])"],
        "(n)->(n)",
        target="parallel",
        cache=True,
    )
    def add_one(values, result):
        for i in range(values.size):
            result[i] = values[i] + 1.0

    np.testing.assert_array_equal(add_one(np.arange(4.0)), np.arange(1.0, 5.0))


@pytest.mark.threads
def test_njit_parallel_keeps_a_thread_per_core(thread_pool):
    import numba
    from numba import config, njit, prange

    require_global_nrt()
    # by default the number of cores the runtime reports (half its threads)
    assert config.NUMBA_NUM_THREADS == thread_pool.cores

    sum_squares, thread_ids = parallel_functions()
    np.testing.assert_allclose(sum_squares(VALUES), np.sum(VALUES * VALUES))
    assert sum_squares.targetoptions["parallel"] is True
    llvm_ir = sum_squares.inspect_llvm(sum_squares.signatures[0])
    # the loop body is a function of its own, handed to the threads
    assert "__numba_parfor_gufunc" in llvm_ir
    assert numba.threading_layer() == "workqueue"
    # the iterations really ran in a thread per core
    assert len(set(thread_ids(100000))) == numba.get_num_threads() == thread_pool.cores
    assert thread_pool.free() == thread_pool.size - numba_threads(thread_pool)

    # a function compiled after the threads were started runs in them too
    @njit(parallel=True)
    def scale(values, factor):
        out = np.empty_like(values)
        for i in prange(values.size):
            out[i] = values[i] * factor
        return out

    np.testing.assert_allclose(scale(VALUES, 3.0), VALUES * 3.0)
    assert thread_pool.free() == thread_pool.size - numba_threads(thread_pool)


@pytest.mark.threads
def test_array_method_in_prange():
    # ("Cannot cast range_iter_int64 to range_iter_int32" on wasm32)
    from numba import njit, prange

    require_global_nrt()

    @njit(parallel=True)
    def row_means(matrix):
        out = np.zeros(matrix.shape[0])
        for i in prange(matrix.shape[0]):
            out[i] = matrix[i].mean()
        return out

    matrix = np.arange(20000.0).reshape(200, 100)
    np.testing.assert_allclose(row_means(matrix), matrix.mean(axis=1))


@pytest.mark.threads
def test_prange_over_int64():
    # ("invalid cast opcode for cast from 'i64' to 'i32'" on wasm32)
    from numba import njit, prange

    require_global_nrt()

    @njit("void(i8, i8, f8[::1])", parallel=True)
    def fill(start, stop, out):
        for i in prange(start, stop):
            out[i] = i

    out = np.zeros(1000)
    fill(100, 900, out)
    expected = np.zeros(1000)
    expected[100:900] = np.arange(100, 900)
    np.testing.assert_array_equal(out, expected)


@pytest.mark.threads
def test_set_num_threads(thread_pool):
    import numba

    require_global_nrt()
    sum_squares, thread_ids = parallel_functions()
    cores = thread_pool.cores
    # more than numba has is an error, as everywhere
    for count in (0, cores + 1, 64):
        with pytest.raises(ValueError, match=f"between 1 and {cores}"):
            numba.set_num_threads(count)
    for count in range(1, cores + 1):
        numba.set_num_threads(count)
        assert len(set(thread_ids(100000))) == count
    assert thread_pool.free() == thread_pool.size - numba_threads(thread_pool)


@pytest.mark.threads
def test_python_threads_afterwards(thread_pool):
    import threading

    require_global_nrt()
    sum_squares, thread_ids = parallel_functions()
    assert len(set(thread_ids(100000))) == thread_pool.cores
    # numba keeps its threads; Python gets the other ones, and they can call
    # parallel code too. One at a time: numba's threading layer here
    # (workqueue) is not made for two callers at once, the results were
    # wrong then (KNOWN_ISSUES.md).
    left = thread_pool.size - numba_threads(thread_pool)
    barrier = threading.Barrier(left)
    one_at_a_time = threading.Lock()
    results = []

    def work():
        barrier.wait(60)
        with one_at_a_time:
            results.append(len(set(thread_ids(100000))))

    threads = [threading.Thread(target=work) for _ in range(left)]
    for thread in threads:
        thread.start()
    with pytest.raises(RuntimeError, match="can't start new thread"):
        threading.Thread(target=print).start()
    for thread in threads:
        thread.join(120)
    assert results == [thread_pool.cores] * left
    assert thread_pool.free() == left


@pytest.mark.no_threads
def test_njit_parallel_falls_back_to_serial_pipeline():
    from numba import config, njit, prange

    require_global_nrt()

    assert config.NUMBA_DEFAULT_NUM_THREADS == 1
    assert config.NUMBA_NUM_THREADS == 1

    @njit(parallel=True)
    def sum_squares(values):
        total = 0.0
        for i in prange(values.size):
            total += values[i] * values[i]
        return total

    values = np.arange(1000.0)
    np.testing.assert_allclose(sum_squares(values), np.sum(values * values))

    # The public spelling remains accepted for downstream libraries, while the
    # dispatcher records that Emscripten compiled the serial implementation.
    assert sum_squares.targetoptions["parallel"] is False
    llvm_ir = sum_squares.inspect_llvm(sum_squares.signatures[0])
    assert "__numba_parfor_gufunc" not in llvm_ir


@pytest.mark.no_threads
def test_number_of_threads_without_threads():
    # (raised "the runtime has no thread left"; pynndescent asks)
    import numba

    require_global_nrt()

    @numba.njit
    def jitted():
        return numba.get_num_threads()

    assert numba.get_num_threads() == jitted() == 1
    numba.set_num_threads(1)
    assert numba.get_num_threads() == 1
    with pytest.raises(ValueError, match="between 1 and 1"):
        numba.set_num_threads(2)


def test_forceobj_object_mode():
    # Object-mode code calls the CPython C API directly from the JIT module.
    from numba import jit

    require_global_helperlib()

    @jit(forceobj=True)
    def build(keys, value):
        out = {}
        for key in keys:
            out[key] = value + len(key)
        return out

    assert build(["a", "bcd"], 10) == {"a": 11, "bcd": 13}


def test_objmode_block_in_njit():
    from numba import njit, objmode

    require_global_nrt()
    require_global_helperlib()

    @njit
    def total(values):
        with objmode(result="float64"):
            result = float(sum(values.tolist()))
        return result * 2.0

    assert total(np.arange(4.0)) == 12.0
