# threaded flavor only: every thread has its own function table and puts the
# call trampoline into it before its first call of a C function
import threading, ctypes

results = []
def work(i):
    # C functions called through the trampoline, and a ctypes callback (a
    # table slot the thread takes for itself)
    assert "abc".upper.__call__() == "ABC"
    assert {}.keys.__call__() is not None
    cb = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int)(lambda x: x * 2)
    results.append(cb(i))
    assert threading.current_thread() is not threading.main_thread()

# two rounds: a worker runs one thread after the other
for round in range(2):
    threads = [threading.Thread(target=work, args=(i,)) for i in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
print("e: threads:", sorted(results))
assert sorted(results) == [0, 0, 2, 2, 4, 4, 6, 6]
