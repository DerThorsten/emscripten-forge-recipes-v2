import sys
import threading
from io import BytesIO

import pytest


def make_pdf(n_pages):
    """a PDF with the text "Page <number>" and a red rectangle on each page"""
    font = 3 + 2 * n_pages
    kids = " ".join(f"{3 + 2 * i} 0 R" for i in range(n_pages))
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {n_pages} >>",
    ]
    for i in range(n_pages):
        content = (
            f"BT /F1 24 Tf 20 60 Td (Page {i + 1}) Tj ET 1 0 0 rg 20 10 50 30 re f"
        )
        objects += [
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 100]"
            f" /Contents {4 + 2 * i} 0 R"
            f" /Resources << /Font << /F1 {font} 0 R >> >> >>",
            f"<< /Length {len(content)} >>\nstream\n{content}\nendstream",
        ]
    objects.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    pdf = "%PDF-1.4\n"
    xref = "0000000000 65535 f \n"
    for number, body in enumerate(objects, 1):
        xref += f"{len(pdf):010} 00000 n \n"
        pdf += f"{number} 0 obj\n{body}\nendobj\n"
    size = len(objects) + 1
    pdf += (
        f"xref\n0 {size}\n{xref}trailer\n<< /Size {size} /Root 1 0 R >>\n"
        f"startxref\n{len(pdf)}\n%%EOF\n"
    )
    return pdf.encode()


def content_config():
    from docling_parse.pdf_parser import ContentConfig, ContentLevel

    return ContentConfig(
        word_cells_content_level=ContentLevel.COMPUTE_AND_MATERIALIZE,
        line_cells_content_level=ContentLevel.COMPUTE_AND_MATERIALIZE,
    )


def parse(n_pages):
    """the pages, parsed one after the other in the calling thread"""
    from docling_parse.pdf_parser import DoclingPdfParser

    doc = DoclingPdfParser(loglevel="fatal").load(
        path_or_stream=BytesIO(make_pdf(n_pages)), content_config=content_config()
    )
    return dict(doc.iterate_pages())


def words(page):
    from docling_core.types.doc.page import TextCellUnit

    return [cell.text for cell in page.iterate_cells(unit_type=TextCellUnit.WORD)]


def threaded_parser(render=False, **config):
    from docling_parse.pdf_parser import (
        DoclingThreadedPdfParser,
        RenderConfig,
        ThreadedPdfParserConfig,
    )

    if render:
        config["render_config"] = RenderConfig()
        config["render_config"].scale = 1.0
    return DoclingThreadedPdfParser(
        ThreadedPdfParserConfig(page_content_config=content_config(), **config)
    )


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "docling_parse" not in sys.modules
    assert words(parse(1)[1]) == ["Page", "1"]


def test_parse_text():
    pages = parse(3)
    assert [words(pages[i]) for i in (1, 2, 3)] == [
        ["Page", "1"],
        ["Page", "2"],
        ["Page", "3"],
    ]


@pytest.mark.threads
def test_pages_in_parallel(thread_pool):
    expected = parse(12)
    # with room for one result the workers wait until it is taken
    parser = threaded_parser(threads=3, max_concurrent_results=1)
    key = parser.load(BytesIO(make_pdf(12)))
    pages = {}
    for result in parser.iterate_results():
        assert result.success, result.error_message
        if not pages:
            # all three workers run
            assert thread_pool.free() == thread_pool.size - 3
        pages[result.page_number] = result.get_page()
    parser.unload(key)
    assert pages.keys() == expected.keys()
    for number, page in pages.items():
        assert page.model_dump() == expected[number].model_dump()
    assert thread_pool.free() == thread_pool.size


@pytest.mark.threads
def test_render_in_parallel(thread_pool):
    parser = threaded_parser(render=True, threads=3)
    key = parser.load(BytesIO(make_pdf(6)))
    numbers = set()
    for result in parser.iterate_results():
        assert result.success, result.error_message
        numbers.add(result.page_number)
        image = result.get_image().convert("RGB")
        assert image.size == (200, 100)
        assert image.getpixel((45, 75)) == (255, 0, 0)
        assert image.getpixel((150, 75)) == (255, 255, 255)
    parser.unload(key)
    assert numbers == set(range(1, 7))
    assert thread_pool.free() == thread_pool.size


@pytest.mark.threads
@pytest.mark.parametrize("config", [{}, {"threads": 64}])
def test_more_threads_than_the_pool_has(thread_pool, config):
    # the default (one per core) and too many: those that start do all pages
    parser = threaded_parser(**config)
    key = parser.load(BytesIO(make_pdf(70)))
    numbers = [result.page_number for result in parser.iterate_results()]
    parser.unload(key)
    assert sorted(numbers) == list(range(1, 71))
    assert thread_pool.free() == thread_pool.size


@pytest.mark.threads
def test_no_free_thread(thread_pool):
    parser = threaded_parser()
    key = parser.load(BytesIO(make_pdf(3)))

    stop = threading.Event()
    threads = []
    for _ in range(thread_pool.free()):
        threads.append(threading.Thread(target=stop.wait))
        threads[-1].start()
    try:
        with pytest.raises(RuntimeError, match="can't start a worker thread"):
            parser.has_tasks()
    finally:
        stop.set()
        for thread in threads:
            thread.join()

    # and it works once there are free threads again
    numbers = [result.page_number for result in parser.iterate_results()]
    parser.unload(key)
    assert sorted(numbers) == [1, 2, 3]
