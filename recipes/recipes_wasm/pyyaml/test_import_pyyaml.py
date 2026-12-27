import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (yaml is not imported here: the first test imports it in a thread)

DOCUMENT = """
name: emscripten-forge
platforms: [emscripten-wasm32, emscripten-wasm64]
pool: {size: 4, cores: 2}
threads: true
ratio: 0.5
text: |
  two
  lines
anchor: &a [1, 2]
alias: *a
"""
DATA = {
    "name": "emscripten-forge",
    "platforms": ["emscripten-wasm32", "emscripten-wasm64"],
    "pool": {"size": 4, "cores": 2},
    "threads": True,
    "ratio": 0.5,
    "text": "two\nlines\n",
    "anchor": [1, 2],
    "alias": [1, 2],
}


def work(count):
    """load and dump with the C classes (libyaml)"""
    import yaml

    data = yaml.load(DOCUMENT, Loader=yaml.CSafeLoader)
    data["items"] = [{"id": i, "name": f"item {i}"} for i in range(count)]
    text = yaml.dump(data, Dumper=yaml.CSafeDumper, sort_keys=True)
    return text, yaml.load(text, Loader=yaml.CSafeLoader)


def check(result, count):
    import yaml

    text, data = result
    assert data == DATA | {"items": [{"id": i, "name": f"item {i}"} for i in range(count)]}
    # the Python classes read and write the same
    assert yaml.safe_load(text) == data
    assert yaml.safe_dump(data, sort_keys=True) == text


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "yaml" not in sys.modules
    import yaml

    assert yaml.__with_libyaml__
    check(work(20), 20)


def test_work():
    import yaml

    assert yaml.__with_libyaml__
    assert yaml.load(DOCUMENT, Loader=yaml.CSafeLoader) == DATA
    check(work(20), 20)


def test_error():
    import yaml

    with pytest.raises(yaml.YAMLError):
        yaml.load("a: [1, 2", Loader=yaml.CSafeLoader)


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    counts = list(range(10, 210, 25))
    expected = [work(count) for count in counts]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            results = list(pool.map(work, counts))
            assert results == expected
    for count, result in zip(counts, results):
        check(result, count)


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(20)
    assert thread_pool.free() == thread_pool.size
