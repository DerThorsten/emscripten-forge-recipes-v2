import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (h5py is not imported here: the first test imports it in a thread)


def work(number):
    """write a file (chunked and compressed dataset, attributes, a string
    dataset), read it again"""
    import h5py
    import numpy as np

    data = np.arange(20_000, dtype="f8").reshape(200, 100) * number
    path = f"work_{number}.h5"
    with h5py.File(path, "w") as f:
        dset = f.create_dataset("group/data", data=data, chunks=(50, 50), compression="gzip", shuffle=True)
        dset.attrs["number"] = number
        f["names"] = [f"name {i}" for i in range(number + 1)]
    with h5py.File(path, "r") as f:
        dset = f["group/data"]
        assert dset.compression == "gzip"
        np.testing.assert_array_equal(dset[...], data)
        return (
            float(dset[10:20, ::7].sum()),
            int(dset.attrs["number"]),
            [name.decode() for name in f["names"][...]],
            sorted(f.keys()),
        )


def check(result, number):
    import numpy as np

    total, attribute, names, keys = result
    assert total == np.arange(20_000).reshape(200, 100)[10:20, ::7].sum() * number
    assert attribute == number
    assert names == [f"name {i}" for i in range(number + 1)]
    assert keys == ["group", "names"]


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "h5py" not in sys.modules
    check(work(3), 3)


def test_work():
    check(work(3), 3)


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    numbers = list(range(1, 9))
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            for number, result in zip(numbers, pool.map(work, numbers)):
                check(result, number)


@pytest.mark.threads
def test_two_threads_read_one_file():
    import h5py
    import numpy as np

    data = np.arange(100_000, dtype="i8").reshape(1000, 100)
    with h5py.File("shared.h5", "w") as f:
        f.create_dataset("data", data=data, chunks=(100, 100), compression="gzip")
    with h5py.File("shared.h5", "r") as f, ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(range(0, 1000, 10)) * 3
        sums = list(pool.map(lambda row: int(f["data"][row : row + 10].sum()), rows))
    assert sums == [int(data[row : row + 10].sum()) for row in rows]


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(3)
    assert thread_pool.free() == thread_pool.size


def test_import():
    import h5py
    import h5py._conv
    import h5py._errors
    import h5py._objects
    import h5py._proxy
    import h5py.defs
    import h5py.h5
    import h5py.h5a
    import h5py.h5d
    import h5py.h5f
    import h5py.h5fd
    import h5py.h5g
    import h5py.h5i
    import h5py.h5l
    import h5py.h5o
    import h5py.h5p
    import h5py.h5r
    import h5py.h5s
    import h5py.h5t
    import h5py.h5z
    import h5py.utils

def test_usage():
    import h5py

    with h5py.File("mytestfile.hdf5", "a") as f:
        dset = f.create_dataset("mydataset", (100,), dtype="i")
        grp = f.create_group("subgroup")
        dset2 = grp.create_dataset("another_dataset", (50,), dtype="f")

        assert f.name == "/"
        assert dset.name == "/mydataset"
        assert dset2.name == "/subgroup/another_dataset"

    f = h5py.File("mytestfile.hdf5", "r")
    assert sorted(list(f.keys())) == ["mydataset", "subgroup"]


def test_dimscales(tmp_path):
    """Exercises the HL dimscale reopen path across a File close/open cycle."""
    import h5py

    path = str(tmp_path / "dimscales.h5")
    with h5py.File(path, "w") as f:
        scale = f.create_dataset("x", data=[0.0, 1.0, 2.0, 3.0])
        scale.make_scale("x")
        data = f.create_dataset("temp", data=[10.0, 20.0, 30.0, 40.0])
        data.dims[0].attach_scale(scale)

    with h5py.File(path, "r") as f:
        assert h5py.h5ds.is_scale(f["x"].id)
        assert f["temp"].dims[0][0].name == "/x"