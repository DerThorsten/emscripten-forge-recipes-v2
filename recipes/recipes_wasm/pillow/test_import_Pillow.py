import io
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (PIL is not imported here: the first test imports it in a thread)


def work(shade):
    """draw, resize, blur, rotate, and a round trip through png and jpeg"""
    from PIL import Image, ImageDraw, ImageFilter

    img = Image.new("RGB", (64, 64), (shade, 0, 0))
    ImageDraw.Draw(img).rectangle([16, 16, 47, 47], fill=(0, shade, 255))
    small = img.resize((32, 32), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1)).rotate(90)
    png = io.BytesIO()
    small.save(png, format="PNG")
    png.seek(0)
    from_png = Image.open(png)
    from_png.load()
    jpeg = io.BytesIO()
    img.save(jpeg, format="JPEG", quality=95)
    jpeg.seek(0)
    from_jpeg = Image.open(jpeg)
    from_jpeg.load()
    return img.tobytes(), from_png.tobytes(), from_jpeg.tobytes()


def check(result, shade):
    from PIL import Image

    img, from_png, from_jpeg = (Image.frombytes("RGB", size, data) for size, data in zip([(64, 64), (32, 32), (64, 64)], result))
    assert img.getpixel((0, 0)) == (shade, 0, 0)
    assert img.getpixel((32, 32)) == (0, shade, 255)
    # the middle of the rectangle is still its colour after resize, blur and png
    assert from_png.getpixel((16, 16)) == (0, shade, 255)
    assert from_png.getpixel((1, 1)) == (shade, 0, 0)
    # jpeg is lossy
    assert all(abs(a - b) < 12 for a, b in zip(from_jpeg.getpixel((32, 32)), (0, shade, 255)))


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "PIL" not in sys.modules
    check(work(200), 200)


def test_work():
    check(work(200), 200)


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    shades = list(range(20, 250, 15))
    expected = [work(shade) for shade in shades]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            results = list(pool.map(work, shades))
            assert results == expected
    for shade, result in zip(shades, results):
        check(result, shade)


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    work(200)
    assert thread_pool.free() == thread_pool.size


def test_pillow():
    import io

    from PIL import Image, ImageDraw, ImageOps

    img = Image.new("RGB", (4, 4), color=(0, 0, 0))
    ctx = ImageDraw.Draw(img)
    ctx.line([0, 0, 3, 0, 3, 3, 0, 3, 0, 0], (255, 0, 0), 1)
    img.putpixel((1, 1), (0, 255, 0))
    img.putpixel((2, 2), (0, 0, 255))
    img = ImageOps.flip(img)
    assert (
        img.tobytes()
        == b"\xff\x00\x00\xff\x00\x00\xff\x00\x00\xff\x00\x00\xff\x00\x00\x00\x00\x00\x00\x00\xff\xff\x00\x00\xff\x00\x00\x00\xff\x00\x00\x00\x00\xff\x00\x00\xff\x00\x00\xff\x00\x00\xff\x00\x00\xff\x00\x00"
    )
    with io.BytesIO() as byio:
        img.save(byio, format="PNG")

        assert (
            byio.getvalue()
            == b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x04\x00\x00\x00\x04\x08\x02\x00\x00\x00&\x93\t)\x00\x00\x00\x1cIDATx\x9cc\xfc\xcf\x80\x04`\x9c\xff\xff\x19\x18\x98`\x02\x8c\x0c\x0c\x0c\x8c\xc8\xca\x00\xb5\x05\x06\x00\xcbi8B\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        img = Image.open(byio)
        assert (
            img.tobytes()
            == b"\xff\x00\x00\xff\x00\x00\xff\x00\x00\xff\x00\x00\xff\x00\x00\x00\x00\x00\x00\x00\xff\xff\x00\x00\xff\x00\x00\x00\xff\x00\x00\x00\x00\xff\x00\x00\xff\x00\x00\xff\x00\x00\xff\x00\x00\xff\x00\x00"
        )

    with io.BytesIO() as asjpg:
        img.save(asjpg, format="JPEG")
        img = Image.open(asjpg)


def test_features():
    from PIL import features

    for name in ["zlib", "jpg", "jpg_2000", "libtiff", "webp", "littlecms2", "freetype2"]:
        assert features.check(name), name


def test_round_trip():
    import io

    from PIL import Image

    img = Image.new("RGB", (8, 8), color=(10, 200, 30))
    for fmt in ["PNG", "TIFF", "WEBP", "JPEG2000"]:
        with io.BytesIO() as f:
            img.save(f, format=fmt, **({"lossless": True} if fmt == "WEBP" else {}))
            f.seek(0)
            out = Image.open(f)
            out.load()
            assert out.size == (8, 8), fmt
            if fmt != "JPEG2000":
                assert out.convert("RGB").getpixel((3, 3)) == (10, 200, 30), fmt


def test_lcms():
    from PIL import Image, ImageCms

    srgb = ImageCms.createProfile("sRGB")
    lab = ImageCms.createProfile("LAB")
    t = ImageCms.buildTransform(srgb, lab, "RGB", "LAB")
    out = ImageCms.applyTransform(Image.new("RGB", (2, 2), (255, 255, 255)), t)
    assert out.mode == "LAB"


def test_jpeg_modes():
    from PIL import Image

    rgb = Image.new("RGB", (4, 4))
    rgb.save("rgb.jpg")

    gray = Image.new("L", (4, 4))
    gray.save("gray.jpg")

    bw = Image.new("1", (4, 4))
    bw.save("bw.jpg")
