import ctypes

# symbols of the main module (libc) and of libpython, both through dlopen(NULL)
this = ctypes.CDLL(None)
this.strlen.restype = ctypes.c_size_t
this.strlen.argtypes = [ctypes.c_char_p]
print("c: strlen:", this.strlen(b"hello"))
assert this.strlen(b"hello") == 5

# callback: qsort calls back into python (libffi closure)
CMP = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))
calls = []
def cmp(a, b):
    calls.append(1)
    return a[0] - b[0]
arr = (ctypes.c_int * 5)(5, 1, 4, 2, 3)
this.qsort.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t, CMP]
this.qsort.restype = None
this.qsort(arr, 5, ctypes.sizeof(ctypes.c_int), CMP(cmp))
print("c: qsort with callback:", list(arr), "callback calls:", len(calls))
assert list(arr) == [1, 2, 3, 4, 5]

# double / int64 arguments, and the python C API via ctypes.pythonapi
this.pow.restype = ctypes.c_double
this.pow.argtypes = [ctypes.c_double, ctypes.c_double]
assert this.pow(2.0, 10.0) == 1024.0
this.llabs.restype = ctypes.c_longlong
this.llabs.argtypes = [ctypes.c_longlong]
assert this.llabs(-2**40) == 2**40
ctypes.pythonapi.Py_GetVersion.restype = ctypes.c_char_p
print("c: pythonapi.Py_GetVersion:", ctypes.pythonapi.Py_GetVersion())
# variadic
this.snprintf.restype = ctypes.c_int
buf = ctypes.create_string_buffer(32)
# (the fixed arguments must be declared: ctypes then makes a variadic call)
this.snprintf.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p]
this.snprintf(buf, 32, b"%d-%s", ctypes.c_int(7), ctypes.c_char_p(b"x"))
print("c: variadic snprintf:", buf.value)
assert buf.value == b"7-x"
# a struct passed and returned by value (libffi's small struct handling)
class Div(ctypes.Structure):
    _fields_ = [("quot", ctypes.c_int), ("rem", ctypes.c_int)]
this.div.restype = Div
this.div.argtypes = [ctypes.c_int, ctypes.c_int]
d = this.div(17, 5)
print("c: struct by value: div(17, 5) =", (d.quot, d.rem))
assert (d.quot, d.rem) == (3, 2)
print("c: done")
