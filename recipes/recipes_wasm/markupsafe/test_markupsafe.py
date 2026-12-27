import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# markupsafe is not imported at the top of this file: the first test has to
# be the first import, and it runs in a Python thread (threads flavor)


def work(n):
    """Escape and format n rows of a table; returns plain data."""
    from markupsafe import Markup, escape

    class Cell:
        def __init__(self, text):
            self.text = text

        def __html__(self):
            return f"<td>{escape(self.text)}</td>"

    rows = []
    for i in range(n):
        name = f"<user {i}> & \"friends\" 'x' \u00e4\u273f"
        row = Markup("<tr>%s%s</tr>") % (Cell(name), Cell(i))
        rows.append(row)
    table = Markup("\n").join(rows)
    template = Markup("<table class={cls!r}>{body}</table>")
    html = template.format(cls="a<b", body=table)
    return (
        len(html),
        str(rows[-1]),
        html.unescape().count("<user"),
        html.striptags()[:20],
        type(html + "<x>") is Markup and str(html + "<x>").endswith("&lt;x&gt;"),
    )


def known_results():
    import markupsafe
    from markupsafe import Markup, escape

    # the C extension is in use, not the Python fallback
    assert markupsafe._escape_inner.__module__ == "markupsafe._speedups"

    assert escape("<script>alert('x') & \"y\"</script>") == Markup(
        "&lt;script&gt;alert(&#39;x&#39;) &amp; &#34;y&#34;&lt;/script&gt;"
    )
    assert escape(Markup("<b>")) == "<b>"
    assert escape(None) == "None"
    assert escape("\U0001f42e < \u273f") == "\U0001f42e &lt; \u273f"
    assert work(2) == (
        201,
        "<tr><td>&lt;user 1&gt; &amp; &#34;friends&#34; &#39;x&#39; \u00e4\u273f</td><td>1</td></tr>",
        2,
        "<user 0> & \"friends\"",
        True,
    )


@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "markupsafe" not in sys.modules
    known_results()


def test_on_the_main_thread():
    known_results()


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [2000, 3000, 4000, 5000]
    serial = [work(n) for n in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(work, sizes)) == serial


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(10)
    assert thread_pool.free() == thread_pool.size
