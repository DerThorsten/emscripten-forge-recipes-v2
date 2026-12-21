# The checks of the doctests in memory_allocator/test.pyx (the package's own
# compiled test module), written as pytest tests.
import pytest


def test_import_memory_allocator():
    from memory_allocator.memory_allocator import MemoryAllocator

    mem = MemoryAllocator()
    del mem


def test_malloc_calloc_allocarray():
    from memory_allocator.test import TestMemoryAllocator

    mem = TestMemoryAllocator()
    assert mem.malloc(100) != 0
    assert mem.calloc(100, 10) != 0
    assert mem.allocarray(100, 10) != 0
    assert mem.n() == 3
    with pytest.raises(MemoryError):
        mem.malloc(mem.size_t_max())
    with pytest.raises(MemoryError):
        mem.calloc(mem.size_t_max(), 1)


def test_realloc():
    from memory_allocator.test import TestMemoryAllocator

    mem = TestMemoryAllocator()
    ptr = mem.malloc(20)
    mem.realloc(ptr, 21)
    mem.realloc(0, 21)
    ptr = mem.allocarray(20, 8)
    mem.reallocarray(ptr, 21, 8)

    other = TestMemoryAllocator()
    with pytest.raises(ValueError, match="given pointer not found"):
        other.realloc(mem.malloc(20), 21)


def test_aligned():
    from memory_allocator.test import TestMemoryAllocator

    mem = TestMemoryAllocator()
    for i in range(12):
        for ptr in (
            mem.aligned_malloc(2**i, 4048),
            mem.aligned_calloc(2**i, i, 4048),
            mem.aligned_allocarray(2**i, i, 4048),
        ):
            assert ptr == ptr & ~(2**i - 1)
