def test_import_fonttools():
    import fontTools


def test_build_font():
    import io

    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib import TTFont

    pen = TTGlyphPen(None)
    pen.moveTo((0, 0))
    pen.lineTo((0, 500))
    pen.lineTo((500, 500))
    pen.closePath()

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder([".notdef", "A"])
    fb.setupCharacterMap({ord("A"): "A"})
    fb.setupGlyf({".notdef": TTGlyphPen(None).glyph(), "A": pen.glyph()})
    fb.setupHorizontalMetrics({".notdef": (500, 0), "A": (500, 0)})
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable({"familyName": "Test", "styleName": "Regular"})
    fb.setupOS2()
    fb.setupPost()

    buf = io.BytesIO()
    fb.save(buf)
    buf.seek(0)
    font = TTFont(buf)
    assert font.getBestCmap()[ord("A")] == "A"
    assert font["hmtx"]["A"] == (500, 0)


def test_cu2qu():
    from fontTools.cu2qu import curve_to_quadratic

    quads = curve_to_quadratic([(0, 0), (0, 100), (100, 100), (100, 0)], 1.0)
    assert quads[0] == (0, 0) and quads[-1] == (100, 0)
