import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (regex is not imported here: the first test imports it in a thread)

TEXT = "The quick brown fox jumps over the lazy dog. Zwölf Boxkämpfer jagen Viktor quer über den großen Sylter Deich. "


def work(count):
    """compile (a new pattern each time), search, substitute, split, and what
    only regex has: fuzzy matching, unicode properties, nested sets"""
    import regex

    text = TEXT * count
    words = regex.findall(rf"\b\p{{Lu}}\p{{L}}{{{count % 3 + 2},}}\b", text)
    fuzzy = regex.search(r"(?:quikc brwon){e<=4}", text)
    swapped = regex.sub(r"(\w+) (\w+)", r"\2 \1", text, count=count)
    vowels = len(regex.findall(r"[\p{L}&&[aeiouäöü]]", text, flags=regex.V1))
    parts = regex.split(r"[.]\s*", text)
    return len(words), words[:4], fuzzy.span(), fuzzy.fuzzy_counts, swapped[:40], vowels, len(parts)


def known_results():
    import regex

    assert regex.search("o", "foo").end() == 2
    assert regex.findall(r"\p{Lu}\p{Ll}+", "Zwölf Boxkämpfer jagen Viktor") == ["Zwölf", "Boxkämpfer", "Viktor"]
    match = regex.fullmatch(r"(?:hello){e<=2}", "hallo")
    assert match and match.fuzzy_counts == (1, 0, 0)  # one substitution
    assert regex.match(r"(\w)+", "abc").captures(1) == ["a", "b", "c"]
    assert regex.sub(r"(?<=\d)(?=(\d{3})+$)", ",", "1234567") == "1,234,567"
    assert regex.search(r"\((?:[^()]++|(?R))*\)", "f(a(b)c(d(e)))g").group() == "(a(b)c(d(e)))"
    result = work(3)
    assert result[0] == 18  # six capitalized words, three times
    assert result[1] == ["The", "Zwölf", "Boxkämpfer", "Viktor"]
    assert result[4].startswith("quick The fox brown over jumps")
    assert result[6] == 7


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "regex" not in sys.modules
    known_results()


def test_known_results():
    known_results()


@pytest.mark.parametrize("test_input,expected",
    [
        (("o","foo"), 2),
        (("a","bba"), 3),
        (("a","bbbbba"), 6)
    ]
)
def test_regex(test_input,expected):
    import regex
    assert regex.search(*test_input).end() == expected


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    import regex

    counts = list(range(1, 60, 5))
    expected = [work(count) for count in counts]
    regex.purge()  # the threads compile the patterns again
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            assert list(pool.map(work, counts)) == expected


@pytest.mark.threads
def test_two_threads_one_pattern():
    # one compiled pattern on a large text in both threads (regex releases
    # the GIL while it matches a str)
    import regex

    pattern = regex.compile(r"\b(\p{L}+) (?=\p{Lu})")
    text = TEXT * 2_000
    expected = len(pattern.findall(text))
    assert expected == 2_000 * 4
    with ThreadPoolExecutor(max_workers=2) as pool:
        counts = list(pool.map(lambda _: len(pattern.findall(text, concurrent=True)), range(6)))
    assert counts == [expected] * 6


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(3)
    assert thread_pool.free() == thread_pool.size
