import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (lxml is not imported here: the first test imports it in a thread)

STYLESHEET = b"""<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="text"/>
  <xsl:template match="/">
    <xsl:for-each select="//item"><xsl:sort select="@n" data-type="number" order="descending"/>
      <xsl:value-of select="@n"/>,</xsl:for-each>
  </xsl:template>
</xsl:stylesheet>"""


def work(count):
    """parse, xpath, build, serialize, xslt and html of one document"""
    from lxml import etree, html

    text = "<root>" + "".join(f'<item n="{i}">v{i}<sub/></item>' for i in range(count)) + "</root>"
    root = etree.fromstring(text.encode())
    total = root.xpath("sum(//item/@n)")
    even = [e.text for e in root.xpath("//item[@n mod 2 = 0]")]
    etree.SubElement(root, "last").text = "ü"
    out = etree.tostring(root, encoding="utf-8")
    ordered = "".join(str(etree.XSLT(etree.fromstring(STYLESHEET))(root)).split())
    page = html.fromstring(f"<html><body><p class='a'>one<p class='b'>{count}</body></html>")
    return total, even, len(out), out[-22:], ordered, page.xpath("//p[@class='b']/text()")


def check(result, count):
    total, even, length, tail, ordered, paragraph = result
    assert total == count * (count - 1) / 2
    assert even == [f"v{i}" for i in range(0, count, 2)]
    assert tail == b"<last>\xc3\xbc</last></root>"
    assert ordered == "".join(f"{i}," for i in reversed(range(count)))
    assert paragraph == [str(count)]


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "lxml" not in sys.modules
    check(work(100), 100)


def test_work():
    check(work(100), 100)


def test_parse_error():
    from lxml import etree

    with pytest.raises(etree.XMLSyntaxError):
        etree.fromstring(b"<a><b></a>")


def test_objectify_and_builder():
    from lxml import objectify
    from lxml.builder import E

    tree = objectify.fromstring(b"<a><b>1</b><b>2</b><c>text</c></a>")
    assert [int(b) for b in tree.b] == [1, 2]
    assert tree.c.text == "text"
    from lxml import etree

    assert etree.tostring(E.a(E.b("x"), id="1")) == b'<a id="1"><b>x</b></a>'


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    counts = list(range(50, 450, 50))
    expected = [work(count) for count in counts]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            results = list(pool.map(work, counts))
            assert results == expected
    for count, result in zip(counts, results):
        check(result, count)


@pytest.mark.threads
def test_tree_made_in_another_thread():
    # an element made in one thread, read and changed in another one
    from lxml import etree

    with ThreadPoolExecutor(max_workers=1) as pool:
        root = pool.submit(etree.fromstring, b"<root><a>1</a></root>").result()
    etree.SubElement(root, "b").text = "2"
    assert etree.tostring(root) == b"<root><a>1</a><b>2</b></root>"


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(100)
    assert thread_pool.free() == thread_pool.size
