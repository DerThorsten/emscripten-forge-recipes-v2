import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# yarl is not imported at the top of this file: the first test has to be the
# first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Build, quote, join and take apart n URLs; returns plain data."""
    from yarl import URL

    out = []
    for i in range(n):
        base = URL(f"https://user:p%40ss@example.org:8443/a/b{i}/?x=1&x=2#frag")
        url = (base / "caf\u00e9 \u273f" / f"file {i}.txt").with_query(
            {"q": f"a b&c={i}", "\u00e4": "\u00f6"}
        )
        joined = base.join(URL("../other?y=3"))
        out.append(
            (
                str(url),
                url.human_repr(),
                url.path,
                url.query["q"],
                (base.host, base.port, base.user, base.password, base.fragment),
                base.query.getall("x"),
                str(joined),
                str(url.with_scheme("http").with_port(None).with_user(None).origin()),
                url.parent.name,
                URL(str(url)) == url,
            )
        )
    return out


def known_results():
    import yarl
    from yarl import URL

    # the Cython extension is in use, not the Python fallback
    assert yarl._quoting._Quoter.__module__ == "yarl._quoting_c"
    assert yarl._quoting._Unquoter.__module__ == "yarl._quoting_c"

    assert work(2)[1] == (
        "https://user:p%40ss@example.org:8443/a/b1/caf%C3%A9%20%E2%9C%BF/file%201.txt"
        "?q=a+b%26c%3D1&%C3%A4=%C3%B6",
        "https://user:p%40ss@example.org:8443/a/b1/caf\u00e9 \u273f/file 1.txt?q=a b%26c%3D1&\u00e4=\u00f6",
        "/a/b1/caf\u00e9 \u273f/file 1.txt",
        "a b&c=1",
        ("example.org", 8443, "user", "p@ss", "frag"),
        ["1", "2"],
        "https://user:p%40ss@example.org:8443/a/other?y=3",
        "http://example.org",
        "caf\u00e9 \u273f",
        True,
    )
    assert URL("http://\u00e4.example/").raw_host == "xn--4ca.example"  # idna
    with pytest.raises(ValueError):
        URL("http://example.org:port/")


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "yarl" not in sys.modules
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
    work(5)
    assert thread_pool.free() == thread_pool.size
