def test_unicodedata2():
    import unicodedata2

    assert unicodedata2.unidata_version == "18.0.0"
    assert unicodedata2.name("A") == "LATIN CAPITAL LETTER A"
    assert unicodedata2.lookup("SNOWMAN") == "\u2603"
    assert unicodedata2.category("1") == "Nd"
    assert unicodedata2.normalize("NFC", "e\u0301") == "\u00e9"
