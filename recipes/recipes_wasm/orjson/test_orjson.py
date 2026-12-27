import dataclasses
import datetime
import json
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor

import pytest

# (orjson is not imported here: the first test imports it in a thread)


@dataclasses.dataclass
class Item:
    id: int
    name: str
    when: datetime.datetime
    key: uuid.UUID


def data(count):
    return {
        "name": "emscripten-forge ü",
        "numbers": list(range(count)),
        "floats": [i / 7 for i in range(count)],
        "nested": [{"id": i, "text": f"item {i}", "ok": i % 2 == 0, "none": None} for i in range(count)],
    }


def work(count):
    """dumps and loads of plain data (compared with the json module), of
    dataclasses, dates and uuids, sorted and indented"""
    import orjson

    plain = orjson.dumps(data(count))
    assert orjson.loads(plain) == json.loads(plain) == data(count)
    items = [
        Item(i, f"item {i}", datetime.datetime(2026, 1, 1 + i % 28, 12, 30, tzinfo=datetime.timezone.utc), uuid.UUID(int=i))
        for i in range(count)
    ]
    typed = orjson.dumps(items, option=orjson.OPT_SORT_KEYS | orjson.OPT_INDENT_2)
    return plain, typed, orjson.loads(typed)[-1]


def known_results():
    import orjson

    assert orjson.loads('{"name": "Alice", "age": 30, "city": "New York"}') == {"name": "Alice", "age": 30, "city": "New York"}
    assert orjson.dumps({"b": 1, "a": [1.5, None, True, "ü"]}, option=orjson.OPT_SORT_KEYS) == b'{"a":[1.5,null,true,"\xc3\xbc"],"b":1}'
    assert orjson.dumps(datetime.date(2026, 12, 27)) == b'"2026-12-27"'
    with pytest.raises(orjson.JSONDecodeError):
        orjson.loads("{")
    with pytest.raises(orjson.JSONEncodeError):
        orjson.dumps(object())
    plain, typed, last = work(3)
    assert last == {"id": 2, "key": "00000000-0000-0000-0000-000000000002", "name": "item 2", "when": "2026-01-03T12:30:00+00:00"}


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "orjson" not in sys.modules
    known_results()


def test_orjson():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    counts = list(range(100, 900, 100))
    expected = [work(count) for count in counts]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            assert list(pool.map(work, counts)) == expected


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(50)
    assert thread_pool.free() == thread_pool.size
