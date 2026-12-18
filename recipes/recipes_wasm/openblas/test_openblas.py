# The build already runs the OpenBLAS utest and CBLAS ctest under node. Here:
# the installed shared library loads (with the Fortran runtime it needs) and
# computes, also when a thread is the first to load it.
import ctypes
import sys
import threading

import pytest


def ddot():
    lib = ctypes.CDLL(sys.prefix + "/lib/libopenblas.so")
    lib.cblas_ddot.restype = ctypes.c_double
    lib.cblas_ddot.argtypes = [
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_double),
        ctypes.c_int,
    ]
    x = (ctypes.c_double * 3)(1, 2, 3)
    return lib.cblas_ddot(3, x, 1, x, 1)


@pytest.mark.skipif(
    not getattr(sys._emscripten_info, "pthreads", False),
    reason="built without threads",
)
def test_first_load_in_a_thread():
    # libopenblas.so needs libflang_rt.runtime.so: the thread has to load a
    # library that is only named as a dependency
    result = []
    thread = threading.Thread(target=lambda: result.append(ddot()))
    thread.start()
    thread.join()
    assert result == [14.0]


def test_ddot():
    assert ddot() == 14.0
