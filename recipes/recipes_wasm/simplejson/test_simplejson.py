import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# simplejson is not imported at the top of this file: the first test has to
# be the first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Encode and decode a nested document; returns plain data."""
    import collections
    import decimal

    import simplejson

    Point = collections.namedtuple("Point", "x y")
    document = {
        "items": [
            {"id": i, "name": f"item {i} \u00e4\u273f", "value": i / 7, "tags": [str(i)] * (i % 5)}
            for i in range(n)
        ],
        "price": decimal.Decimal("1337.1337"),
        "point": Point(1, 2),
        "big": 2**70,
        "none": None,
    }
    text = simplejson.dumps(document, sort_keys=True, use_decimal=True, namedtuple_as_object=True)
    back = simplejson.loads(text, use_decimal=True)
    pretty = simplejson.dumps(document, indent=2, ensure_ascii=False)
    with pytest.raises(simplejson.JSONDecodeError):
        simplejson.loads(text[:-1])
    pairs = simplejson.loads('{"b": 1, "a": 2}', object_pairs_hook=list)
    return text, back["price"], back["point"], back["big"], len(pretty), pairs


def known_results():
    import decimal

    import simplejson
    from simplejson import decoder, encoder, scanner

    # the C extension is in use, not the Python fallback
    assert encoder.c_make_encoder is not None
    assert scanner.c_make_scanner is not None
    assert decoder.scanstring.__module__ == "simplejson._speedups"

    text, price, point, big, length, pairs = work(50)
    assert text.startswith('{"big": 1180591620717411303424, "items": [{"id": 0, ')
    assert text.endswith('"none": null, "point": {"x": 1, "y": 2}, "price": 1337.1337}')
    assert price == decimal.Decimal("1337.1337")
    assert (point, big) == ({"x": 1, "y": 2}, 2**70)
    assert length > len(text)
    assert pairs == [("b", 1), ("a", 2)]
    assert simplejson.loads(text)["items"][49] == {
        "id": 49,
        "name": "item 49 \u00e4\u273f",
        "value": 7.0,
        "tags": ["49"] * 4,
    }


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "simplejson" not in sys.modules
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
    work(50)
    assert thread_pool.free() == thread_pool.size
