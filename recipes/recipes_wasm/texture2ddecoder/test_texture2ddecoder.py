def test_decode_astc():
    import texture2ddecoder

    width, height = 64, 64
    decoded = texture2ddecoder.decode_astc(b"\x00" * 4096, width, height, 4, 4)
    assert isinstance(decoded, bytes)
    assert len(decoded) == width * height * 4


def test_decode_bc1():
    import texture2ddecoder

    # one 4x4 block, both colors black: every pixel is opaque black (BGRA)
    # (src/Texture2DDecoder/bcn.cpp: with color0 <= color1, index 0 is
    # color0, alpha 255; the output is BGRA as in the package's own tests)
    decoded = texture2ddecoder.decode_bc1(b"\x00" * 8, 4, 4)
    assert decoded == b"\x00\x00\x00\xff" * 16

    # color0 = 0xF800 (pure red in RGB565), every index 0: opaque red
    decoded = texture2ddecoder.decode_bc1(b"\x00\xf8\x00\x00" + b"\x00" * 4, 4, 4)
    assert decoded == b"\x00\x00\xff\xff" * 16
