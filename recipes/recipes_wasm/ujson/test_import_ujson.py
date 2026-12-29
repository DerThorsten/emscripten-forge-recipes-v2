import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# ujson is not imported at the top of this file: the first test has to be the
# first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Encode and decode a nested document; returns plain data."""
    import ujson

    document = {
        "items": [
            {"id": i, "name": f"item {i} \u00e4\u273f", "value": i / 7, "tags": [str(i)] * (i % 5)}
            for i in range(n)
        ],
        "big": 2**63 - 1,
        "none": None,
        "flags": [True, False],
    }
    text = ujson.dumps(document, sort_keys=True)
    pretty = ujson.dumps(document, indent=2, ensure_ascii=False)
    with pytest.raises(ujson.JSONDecodeError):
        ujson.loads(text[:-1])
    return text, len(pretty), ujson.loads(text) == document, ujson.loads(pretty) == document


def check_work():
    import json

    text, length, same, same_pretty = work(50)
    assert same and same_pretty
    assert json.loads(text)["items"][49] == {
        "id": 49,
        "name": "item 49 \u00e4\u273f",
        "value": 7.0,
        "tags": ["49"] * 4,
    }
    assert text.startswith('{"big":9223372036854775807,"flags":[true,false],"items":[{"id":0,')
    assert length > len(text)


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "ujson" not in sys.modules
    known_results()
    check_work()


def test_on_the_main_thread():
    known_results()
    check_work()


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


def known_results():
    import decimal
    import json
    import math

    import ujson


    def assert_almost_equal(a, b):
        assert round(abs(a - b), 7) == 0

    # test_encode_decimal
    sut = decimal.Decimal("1337.1337")
    encoded = ujson.encode(sut)
    decoded = ujson.decode(encoded)
    assert decoded == 1337.1337

    # test_write_escaped_string
    assert "\"\\u003cimg src='\\u0026amp;'\\/\\u003e\"" == ujson.dumps(
        "<img src='&amp;'/>", encode_html_chars=True
    )

    # test_double_long_issue
    sut = {"a": -4342969734183514}
    encoded = json.dumps(sut)
    decoded = json.loads(encoded)
    assert sut == decoded
    encoded = ujson.encode(sut)
    decoded = ujson.decode(encoded)
    assert sut == decoded

    # test_double_long_decimal_issue
    sut = {"a": -12345678901234.56789012}
    encoded = json.dumps(sut)
    decoded = json.loads(encoded)
    assert sut == decoded
    encoded = ujson.encode(sut)
    decoded = ujson.decode(encoded)
    assert sut == decoded

    # test_encode_decode_long_decimal
    sut = {"a": -528656961.4399388}
    encoded = ujson.dumps(sut)
    ujson.decode(encoded)

    # test_decimal_decode_test
    sut = {"a": 4.56}
    encoded = ujson.encode(sut)
    decoded = ujson.decode(encoded)
    assert_almost_equal(sut["a"], decoded["a"])

    # test_encode_double_conversion
    test_input = math.pi
    output = ujson.encode(test_input)
    assert round(test_input, 5) == round(json.loads(output), 5)
    assert round(test_input, 5) == round(ujson.decode(output), 5)

    # test_encode_double_neg_conversion
    test_input = -math.pi
    output = ujson.encode(test_input)

    assert round(test_input, 5) == round(json.loads(output), 5)
    assert round(test_input, 5) == round(ujson.decode(output), 5)

    # test_encode_array_of_nested_arrays
    test_input = [[[[]]]] * 20
    output = ujson.encode(test_input)
    assert test_input == json.loads(output)
    # assert output == json.dumps(test_input)
    assert test_input == ujson.decode(output)

    # test_encode_array_of_doubles
    test_input = [31337.31337, 31337.31337, 31337.31337, 31337.31337] * 10
    output = ujson.encode(test_input)
    assert test_input == json.loads(output)
    # assert output == json.dumps(test_input)
    assert test_input == ujson.decode(output)

    # test_encode_string_conversion2
    test_input = "A string \\ / \b \f \n \r \t"
    output = ujson.encode(test_input)
    assert test_input == json.loads(output)
    assert output == '"A string \\\\ \\/ \\b \\f \\n \\r \\t"'
    assert test_input == ujson.decode(output)

    # test_encode_unicode_bmp
    s = "\U0001f42e\U0001f42e\U0001f42d\U0001f42d"  # 🐮🐮🐭🐭
    encoded = ujson.dumps(s)
    encoded_json = json.dumps(s)

    if len(s) == 4:
        assert len(encoded) == len(s) * 12 + 2
    else:
        assert len(encoded) == len(s) * 6 + 2

    assert encoded == encoded_json
    decoded = ujson.loads(encoded)
    assert s == decoded

    # ujson outputs a UTF-8 encoded str object
    encoded = ujson.dumps(s, ensure_ascii=False)

    # json outputs an unicode object
    encoded_json = json.dumps(s, ensure_ascii=False)
    assert len(encoded) == len(s) + 2  # original length + quotes
    assert encoded == encoded_json
    decoded = ujson.loads(encoded)
    assert s == decoded

    # test_encode_symbols
    s = "\u273f\u2661\u273f"  # ✿♡✿
    encoded = ujson.dumps(s)
    encoded_json = json.dumps(s)
    assert len(encoded) == len(s) * 6 + 2  # 6 characters + quotes
    assert encoded == encoded_json
    decoded = ujson.loads(encoded)
    assert s == decoded

    # ujson outputs a UTF-8 encoded str object
    encoded = ujson.dumps(s, ensure_ascii=False)

    # json outputs an unicode object
    encoded_json = json.dumps(s, ensure_ascii=False)
    assert len(encoded) == len(s) + 2  # original length + quotes
    assert encoded == encoded_json
    decoded = ujson.loads(encoded)
    assert s == decoded

    # test_encode_list_conversion
    test_input = [1, 2, 3, 4]
    output = ujson.encode(test_input)
    assert test_input == json.loads(output)
    assert test_input == ujson.decode(output)

    # test_encode_dict_conversion
    test_input = {"k1": 1, "k2": 2, "k3": 3, "k4": 4}
    output = ujson.encode(test_input)
    assert test_input == json.loads(output)
    assert test_input == ujson.decode(output)
    assert test_input == ujson.decode(output)

    # test_encode_to_utf8
    test_input = b"\xe6\x97\xa5\xd1\x88".decode("utf-8")
    enc = ujson.encode(test_input, ensure_ascii=False)
    dec = ujson.decode(enc)
    assert enc == json.dumps(test_input, ensure_ascii=False)
    assert dec == json.loads(enc)

    # test_decode_from_unicode
    test_input = '{"obj": 31337}'
    dec1 = ujson.decode(test_input)
    dec2 = ujson.decode(str(test_input))
    assert dec1 == dec2
