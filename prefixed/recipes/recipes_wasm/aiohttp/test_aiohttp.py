def test_import():
    import aiohttp


def test_c_extensions():
    # the compiled parser (llhttp) and writer are used, not the Python fallback
    from aiohttp import _http_parser, _http_writer, http_parser, http_writer

    assert http_parser.HttpRequestParser is _http_parser.HttpRequestParser
    assert http_writer._serialize_headers is _http_writer._serialize_headers
