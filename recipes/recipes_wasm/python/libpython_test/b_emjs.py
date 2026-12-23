import sys, os, time, tempfile, signal

# --- trampolines: C functions called with a mismatched signature -----------
# METH_NOARGS builtins through the generic call path (tp_call / vectorcall
# fallbacks and method descriptors)
assert {}.keys.__call__() is not None
assert "abc".upper.__call__() == "ABC"
assert str.upper("abc") == "ABC"
assert list.copy.__call__([1, 2]) == [1, 2]
assert object.__sizeof__.__call__(1) > 0
assert type.__dict__["__dict__"].__get__(int) is not None   # getter
import functools
assert functools.partial(dict.keys, {1: 2})() is not None
assert functools.reduce(lambda a, b: a + b, map(int.bit_length, [1, 2, 4])) == 6


class P:
    @property
    def x(self):
        return 1
assert P().x == 1

import datetime
now = datetime.datetime.now()
print("b: datetime.now:", now)

# exceptions
try:
    1 / 0
except ZeroDivisionError as e:
    print("b: exception:", repr(e))
try:
    def rec(n):
        return rec(n + 1)
    rec(0)
except RecursionError as e:
    print("b: RecursionError ok")

# generators / coroutines
def gen():
    x = yield 1
    yield x * 2
g = gen()
assert next(g) == 1 and g.send(21) == 42
# (asyncio.run needs socketpair, which emscripten does not have: drive the
# coroutine by hand)
import types
@types.coroutine
def tick():
    yield
async def co():
    await tick()
    return 7
c = co()
c.send(None)
try:
    c.send(None)
except StopIteration as e:
    assert e.value == 7
print("b: generators and coroutines ok")

# time
t = time.time()
print("b: time.time:", t, "monotonic:", time.monotonic(), "perf:", time.perf_counter())
assert t > 1.7e9
time.sleep(0.01)

# os / files
print("b: listdir count:", len(os.listdir(sys.prefix)))
d = tempfile.mkdtemp()
p = os.path.join(d, "f.txt")
with open(p, "w") as f:
    f.write("content")
with open(p) as f:
    assert f.read() == "content"
print("b: stat size:", os.stat(p).st_size, "getuid:", os.getuid(), "umask:", oct(os.umask(0o22)))
# ioctl goes through CPython's own __syscall_ioctl (libpython_shared.c):
# open() above needs its FIOCLEX; FIONBIO is implemented there with fcntl
import fcntl, struct
FIONBIO = 0x5421
with open(p) as f:
    assert os.get_blocking(f.fileno())
    fcntl.ioctl(f, FIONBIO, struct.pack("i", 1))
    assert not os.get_blocking(f.fileno())
    os.set_inheritable(f.fileno(), True)
print("b: ioctl ok")
os.remove(p)
os.rmdir(d)

# signal check path (_Py_CheckEmscriptenSignals) + a python level handler
got = []
signal.signal(signal.SIGINT, lambda *a: got.append(a[0]))
signal.raise_signal(signal.SIGINT)
for i in range(200000):
    pass
print("b: signal handler got:", got)
assert got == [signal.SIGINT]
print("b: done")
