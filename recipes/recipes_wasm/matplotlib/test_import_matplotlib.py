import io
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

# (matplotlib is not imported here: the first test imports it in a thread)


def render(red):
    """A 100x100 picture drawn with Agg: the lower half in the colour
    (red, 0, 0), text in the upper half. Without pyplot, whose figure
    list is not made for threads."""
    import numpy as np
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    fig = Figure(figsize=(2, 2), dpi=50)
    canvas = FigureCanvasAgg(fig)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.fill([0, 1, 1, 0], [0, 0, 0.5, 0.5], color=(red / 255, 0, 0), antialiased=False)
    ax.text(0.5, 0.75, "emforge", ha="center", va="center", color="black")
    ax.plot(np.linspace(0, 1, 50), 0.6 + 0.02 * np.sin(np.linspace(0, 20, 50)))
    canvas.draw()
    return np.array(canvas.buffer_rgba())


def check(picture, red):
    assert picture.shape == (100, 100, 4)
    assert picture[75, 50].tolist() == [red, 0, 0, 255]  # (row 0 is the top)
    assert picture[2, 2].tolist() == [255, 255, 255, 255]
    # the text (ft2font) left dark pixels in the upper quarter
    assert (picture[10:40, :, :3].sum(axis=2) < 200).sum() > 20


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread():
    assert "matplotlib" not in sys.modules
    picture = render(200)
    check(picture, 200)

    # as a png file and back (_image, _png through pillow)
    from matplotlib import image

    png = io.BytesIO()
    image.imsave(png, picture, format="png")
    assert png.getvalue().startswith(b"\x89PNG")
    png.seek(0)
    assert (image.imread(png, format="png") * 255).round().astype("uint8").tolist() == picture.tolist()


def test_render():
    check(render(200), 200)


def test_matplotlib(tmp_path):
    tmp_path = Path(tmp_path)

    import matplotlib
    import mpl_toolkits

    assert (Path(matplotlib.__file__).parent / 'fontlist.json').exists()

    import matplotlib.pyplot as plt
    import numpy as np

    fig = plt.figure()
    plt.plot(np.sin(np.linspace(0, 20, 100)))
    plt.savefig(tmp_path / 'test.png')
    assert (tmp_path / 'test.png').exists()


def test_import_ft2font():
    import matplotlib.ft2font

    with pytest.raises(Exception):
        matplotlib.ft2font.__path__


@pytest.mark.threads
def test_two_threads_at_the_same_time():
    reds = [10, 60, 110, 160, 210, 250]
    expected = [render(red) for red in reds]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(3):
            for red, picture, serial in zip(reds, pool.map(render, reds), expected):
                check(picture, red)
                assert (picture == serial).all()


@pytest.mark.threads
def test_keeps_no_thread(thread_pool):
    render(200)
    assert thread_pool.free() == thread_pool.size
