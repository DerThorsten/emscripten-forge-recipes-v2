import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# msgspec is not imported at the top of this file: the first test has to be
# the first import, and it runs in a Python thread (threads flavor)

_types = {}


def types():
    """The Struct classes, made once (after the first import)."""
    if not _types:
        import datetime
        from typing import Optional

        import msgspec

        class Item(msgspec.Struct, frozen=True):
            id: int
            name: str
            value: float
            tags: list[str] = []
            when: Optional[datetime.datetime] = None

        class Order(msgspec.Struct, tag="order"):
            items: list[Item]
            note: str = ""

        _types.update(Item=Item, Order=Order)
    return _types["Item"], _types["Order"]


def work(n):
    """Typed JSON and MessagePack there and back; returns plain data."""
    import datetime

    import msgspec

    Item, Order = types()
    order = Order(
        items=[
            Item(
                id=i,
                name=f"item {i} \u00e4\u273f",
                value=i / 8,
                tags=[str(i)] * (i % 3),
                when=datetime.datetime(2026, 1, 1 + i % 28, 12, tzinfo=datetime.timezone.utc),
            )
            for i in range(n)
        ],
        note="n" * n,
    )
    as_json = msgspec.json.encode(order)
    as_msgpack = msgspec.msgpack.encode(order)
    assert msgspec.json.decode(as_json, type=Order) == order
    assert msgspec.msgpack.decode(as_msgpack, type=Order) == order
    assert msgspec.json.Decoder(Order).decode(as_json) == order
    assert msgspec.convert(msgspec.to_builtins(order), Order) == order

    try:
        msgspec.json.decode(b'{"type":"order","items":[{"id":"x","name":"a","value":1}]}', type=Order)
        error = None
    except msgspec.ValidationError as e:
        error = str(e)
    untyped = msgspec.json.decode(as_json)
    return as_json[:62], len(as_json), len(as_msgpack), untyped["items"][-1], error


def known_results():
    head, json_length, msgpack_length, last, error = work(3)
    assert head == b'{"type":"order","items":[{"id":0,"name":"item 0 \xc3\xa4\xe2\x9c\xbf","value"'
    assert json_length > msgpack_length > 100
    assert last == {
        "id": 2,
        "name": "item 2 \u00e4\u273f",
        "value": 0.25,
        "tags": ["2", "2"],
        "when": "2026-01-03T12:00:00Z",
    }
    assert error == "Expected `int`, got `str` - at `$.items[0].id`"


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "msgspec" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [200, 300, 400, 500]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(3)
    assert thread_pool.free() == thread_pool.size
