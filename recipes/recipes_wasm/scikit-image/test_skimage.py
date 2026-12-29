import math
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

# (skimage is not imported here: the first test imports it in a thread)


def work(size):
    """a disk and a square: label, measure, filter, erode, resize, threshold"""
    import numpy as np
    from skimage import draw, filters, measure, morphology, transform

    image = np.zeros((size, size))
    image[draw.disk((size // 4, size // 4), size // 8)] = 1
    image[draw.rectangle((size // 2, size // 2), extent=(size // 4, size // 4))] = 1
    labels = measure.label(image)
    areas = sorted(int(region.area) for region in measure.regionprops(labels))
    edges = filters.sobel(image)
    eroded = morphology.erosion(image, morphology.disk(2))
    small = transform.resize(image, (size // 2, size // 2), anti_aliasing=True)
    threshold = filters.threshold_otsu(filters.gaussian(image, sigma=2))
    return (
        int(labels.max()),
        areas,
        round(float(edges.sum()), 6),
        int(eroded.sum()),
        round(float(small.sum()), 6),
        round(float(threshold), 6),
    )


def check(result, size):
    count, areas, edges, eroded, small, threshold = result
    assert count == 2
    assert areas[1] == (size // 4) ** 2  # the square
    assert areas[0] == pytest.approx(math.pi * (size // 8) ** 2, rel=0.05)  # the disk
    assert edges > 0
    assert 0 < eroded < sum(areas)
    assert small == pytest.approx(sum(areas) / 4, rel=0.02)
    assert 0.2 < threshold < 0.8


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "skimage" not in sys.modules
    check(work(128), 128)


def test_work():
    check(work(128), 128)


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    sizes = [64, 96, 128, 160, 192, 224]
    expected = [work(size) for size in sizes]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(2):
            results = list(pool.map(work, sizes))
            assert results == expected
    for size, result in zip(sizes, results):
        check(result, size)


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    # (what is used here does not reach scipy.fft, which keeps threads)
    work(128)
    assert thread_pool.free() == thread_pool.size


def test_basic():
    import numpy as np
    from skimage import color, data
    from skimage.util import view_as_blocks

    # from skimage import io
    # io.use_plugin('matplotlib', 'imread')

    # get astronaut from skimage.data in grayscale
    a = data.astronaut()
    l = color.rgb2gray(a)#.astype(np.float32)
    assert l.size == 262144
    assert l.shape == (512, 512)

    # size of blocks
    block_shape = (4, 4)
    # see astronaut as a matrix of blocks (of shape block_shape)
    view = view_as_blocks(l, block_shape)
    assert view.shape == (128, 128, 4, 4)

    from skimage.filters import threshold_otsu

    to = threshold_otsu(l)
    assert to.hex() == "0x1.8e00000000000p-2"
    from skimage.color import rgb2gray
    from skimage.data import astronaut
    from skimage.filters import sobel
    from skimage.segmentation import felzenszwalb, quickshift, slic, watershed
    from skimage.util import img_as_float

    img = img_as_float(astronaut()[::2, ::2])

    segments_fz = felzenszwalb(img, scale=100, sigma=0.5, min_size=50)

    segments_slic = slic(img, n_segments=250, compactness=10, sigma=1)

    segments_quick = quickshift(img, kernel_size=3, max_dist=6, ratio=0.5)
    grayscale = rgb2gray(img)
    gradient = sobel(grayscale)
    segments_watershed = watershed(gradient, markers=250, compactness=0.001)
    assert len(np.unique(segments_fz)) == 194
    assert len(np.unique(segments_slic)) == 196
    assert len(np.unique(segments_quick)) == 695
    assert len(np.unique(segments_watershed)) == 256
