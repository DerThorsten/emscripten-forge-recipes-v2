import os
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (lz4 is not imported here: the first test imports it in a thread)


def text(number):
    return b"".join(b"line %d of block %d\n" % (i, number) for i in range(20_000))


def work(number):
    """frame (one call, and in pieces) and block format; the calls release the GIL"""
    import lz4.block
    import lz4.frame

    data = text(number)
    frame = lz4.frame.compress(data, compression_level=3, content_checksum=True)
    assert lz4.frame.decompress(frame) == data
    with lz4.frame.LZ4FrameCompressor() as compressor:
        pieces = compressor.begin() + b"".join(compressor.compress(data[i : i + 5000]) for i in range(0, len(data), 5000))
        pieces += compressor.flush()
    assert lz4.frame.decompress(pieces) == data
    block = lz4.block.compress(data, mode="high_compression")
    assert lz4.block.decompress(block) == data
    return frame, len(pieces), block


def known_results():
    import lz4.block
    import lz4.frame

    frame = lz4.frame.compress(b"a" * 1000)
    assert frame[:4] == b"\x04\x22\x4d\x18"  # the magic number of the frame format
    assert len(frame) < 50
    assert lz4.frame.get_frame_info(frame)["content_size"] == 1000
    assert lz4.frame.decompress(frame) == b"a" * 1000
    assert lz4.block.decompress(lz4.block.compress(b"abc" * 100)) == b"abc" * 100
    with pytest.raises(RuntimeError):
        lz4.frame.decompress(b"not a frame at all")
    frame, pieces, block = work(1)
    assert len(frame) < len(text(1)) / 3 and len(block) < len(text(1)) / 3


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "lz4" not in sys.modules
    known_results()


def test_known_results():
    known_results()


def test_lz4():
    import lz4.frame

    input_data = 20 * 128 * os.urandom(1024)  # Read 20 * 128kb
    compressed = lz4.frame.compress(input_data)
    decompressed = lz4.frame.decompress(compressed)
    assert decompressed == input_data


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    numbers = list(range(8))
    expected = [work(number) for number in numbers]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            assert list(pool.map(work, numbers)) == expected


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(1)
    assert thread_pool.free() == thread_pool.size
