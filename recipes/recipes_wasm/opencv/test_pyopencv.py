import re
import struct
import sys

import numpy as np
import pytest

cv2 = None  # imported by the first test, in a thread


@pytest.fixture(autouse=True)
def cv2_imported(request):
    # without threads the first test is skipped
    global cv2
    if cv2 is None and request.node.name != "test_first_import_in_a_thread":
        import cv2


def blur_and_resize():
    """Functions that go through cv::parallel_for_."""
    img = np.zeros((400, 600, 3), dtype=np.uint8)
    img[100:300, 200:400] = 255
    blurred = cv2.GaussianBlur(img, (9, 9), 0)
    small = cv2.resize(blurred, (300, 200), interpolation=cv2.INTER_AREA)
    return small.shape == (200, 300, 3) and small[100, 150].tolist() == [255, 255, 255]


# (the first test: the other ones use what this thread imported)
@pytest.mark.in_thread
def test_first_import_in_a_thread(thread_pool):
    global cv2
    assert "cv2" not in sys.modules
    import cv2

    assert blur_and_resize()
    # only this thread is taken
    assert thread_pool.free() == thread_pool.size - 1


def test_version():
    assert isinstance(cv2.__version__, str)
    assert len(cv2.__version__) > 0


def test_build_configuration_includes_enabled_backends():
    info = cv2.getBuildInformation()

    # gdal, gdcm and openjpeg are the packages of the channel ("build" would
    # be opencv's bundled openjpeg)
    assert re.search(r"GDAL:\s+\S*libgdal\.a", info)
    assert re.search(r"GDCM:\s+YES", info)
    assert re.search(r"JPEG 2000:\s+OpenJPEG", info)
    assert "Protobuf" in info


def test_jpeg2000_roundtrip_with_openjpeg(tmp_path):
    # through a file: imencode needs cv::tempfile, which opencv does not
    # have on emscripten
    img = (np.arange(64 * 64) % 251).astype(np.uint8).reshape(64, 64)
    path = tmp_path / "image.jp2"

    assert cv2.imwrite(str(path), img, [cv2.IMWRITE_JPEG2000_COMPRESSION_X1000, 1000])
    assert path.read_bytes()[4:8] == b"jP  "

    decoded = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    assert np.array_equal(decoded, img)


def dicom_file(pixels):
    """a minimal DICOM file (secondary capture, 8 bit grayscale, uncompressed)"""

    def element(group, number, vr, value):
        if len(value) % 2:
            value += b" " if vr == b"CS" else b"\0"
        if vr == b"OB":
            head = struct.pack("<HH2sHI", group, number, vr, 0, len(value))
        else:
            head = struct.pack("<HH2sH", group, number, vr, len(value))
        return head + value

    def short(value):
        return struct.pack("<H", value)

    rows, columns = pixels.shape
    sop_class = b"1.2.840.10008.5.1.4.1.1.7"
    meta = (
        element(2, 1, b"OB", b"\0\1")
        + element(2, 2, b"UI", sop_class)
        + element(2, 3, b"UI", b"1.2.3.4")
        + element(2, 0x10, b"UI", b"1.2.840.10008.1.2.1")  # explicit VR, little endian
        + element(2, 0x12, b"UI", b"1.2.3.5")
    )
    data = (
        element(8, 0x16, b"UI", sop_class)
        + element(8, 0x18, b"UI", b"1.2.3.4")
        + element(0x28, 2, b"US", short(1))
        + element(0x28, 4, b"CS", b"MONOCHROME2")
        + element(0x28, 0x10, b"US", short(rows))
        + element(0x28, 0x11, b"US", short(columns))
        + element(0x28, 0x100, b"US", short(8))
        + element(0x28, 0x101, b"US", short(8))
        + element(0x28, 0x102, b"US", short(7))
        + element(0x28, 0x103, b"US", short(0))
        + element(0x7FE0, 0x10, b"OB", pixels.tobytes())
    )
    length = element(2, 0, b"UL", struct.pack("<I", len(meta)))
    return b"\0" * 128 + b"DICM" + length + meta + data


def test_dicom_read_with_gdcm(tmp_path):
    # (square: opencv's DICOM decoder mixes up width and height)
    img = np.arange(8 * 8, dtype=np.uint8).reshape(8, 8)
    path = tmp_path / "image.dcm"
    path.write_bytes(dicom_file(img))

    decoded = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    assert decoded is not None, "imread returned None for a DICOM file"
    assert np.array_equal(decoded, img)


def test_read_with_gdal(tmp_path):
    # an ESRI ASCII grid: only gdal can read it
    values = np.arange(1, 13).reshape(3, 4) + 0.5
    grid = tmp_path / "grid.asc"
    header = "ncols 4\nnrows 3\nxllcorner 0\nyllcorner 0\ncellsize 1\nNODATA_value -9999\n"
    grid.write_text(header + "\n".join(" ".join(map(str, row)) for row in values) + "\n")

    decoded = cv2.imread(str(grid), cv2.IMREAD_LOAD_GDAL | cv2.IMREAD_ANYDEPTH)
    assert decoded is not None, "imread returned None for an ESRI ASCII grid"
    assert np.array_equal(decoded, values)

    # a TIFF through gdal's GTiff driver
    img = np.arange(6 * 8, dtype=np.uint8).reshape(6, 8)
    tiff = str(tmp_path / "image.tif")
    assert cv2.imwrite(tiff, img)
    decoded = cv2.imread(tiff, cv2.IMREAD_LOAD_GDAL | cv2.IMREAD_GRAYSCALE)
    assert np.array_equal(decoded, img)


def test_parallel_for_is_serial(request):
    # built without a parallel framework (WITH_PTHREADS_PF=OFF), also in the
    # threads flavor: cv::parallel_for_ runs in the calling thread. When
    # that changes this test has to say how many threads are kept.
    info = cv2.getBuildInformation()
    assert re.search(r"Parallel framework:\s+none", info)
    assert cv2.getNumThreads() == 1
    # asking for more is not an error and changes nothing
    cv2.setNumThreads(64)
    assert cv2.getNumThreads() == 1
    assert blur_and_resize()
    if sys._emscripten_info.pthreads:
        thread_pool = request.getfixturevalue("thread_pool")
        assert thread_pool.free() == thread_pool.size


def test_mat_creation():
    m = np.zeros((3, 3), dtype=np.float32)
    assert m.shape == (3, 3)
    assert m.dtype == np.float32


def test_basic_core_ops():
    left = np.full((4, 4), 10, dtype=np.uint8)
    right = np.full((4, 4), 30, dtype=np.uint8)

    summed = cv2.add(left, right)
    blended = cv2.addWeighted(left, 0.25, right, 0.75, 0.0)
    norm = cv2.norm(right, left, cv2.NORM_L1)

    assert np.all(summed == 40)
    assert np.all(blended == 25)
    assert norm == 320.0


@pytest.mark.parametrize("extension", [".png", ".jpg"])
def test_imencode_imdecode(extension):
    img = np.zeros((10, 10, 3), dtype=np.uint8)
    img[2:8, 2:8] = [255, 0, 0]
    ok, buf = cv2.imencode(extension, img)
    assert ok, "imencode failed"
    assert len(buf) > 0

    decoded = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    assert decoded is not None, "imdecode returned None"
    assert decoded.shape == (10, 10, 3)


def test_cvtColor():
    img = np.zeros((5, 5, 3), dtype=np.uint8)
    img[:, :] = [100, 150, 200]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    assert gray.shape == (5, 5)
    assert gray.dtype == np.uint8


def test_resize_and_blur():
    img = np.arange(16, dtype=np.uint8).reshape(4, 4)

    resized = cv2.resize(img, (8, 8), interpolation=cv2.INTER_LINEAR)
    blurred = cv2.GaussianBlur(resized, (3, 3), 0)

    assert resized.shape == (8, 8)
    assert blurred.shape == (8, 8)
    assert blurred.dtype == np.uint8


def test_put_text():
    # text is drawn with opencv's bundled harfbuzz
    img = np.zeros((60, 200, 3), dtype=np.uint8)
    cv2.putText(img, "wasm", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255))
    assert img.any()
    (width, height), _ = cv2.getTextSize("wasm", cv2.FONT_HERSHEY_SIMPLEX, 1.0, 1)
    assert width > 0 and height > 0


def test_threshold_and_find_non_zero():
    img = np.zeros((6, 6), dtype=np.uint8)
    img[1:5, 2:4] = 180

    _, binary = cv2.threshold(img, 100, 255, cv2.THRESH_BINARY)
    points = cv2.findNonZero(binary)

    assert binary.sum() == 8 * 255
    assert points is not None
    assert len(points) == 8


def test_photo_denoise_preserves_shape():
    img = np.zeros((12, 12, 3), dtype=np.uint8)
    img[3:9, 3:9] = [40, 120, 200]
    noise = np.full((12, 12, 3), 5, dtype=np.uint8)

    denoised = cv2.fastNlMeansDenoisingColored(cv2.add(img, noise))

    assert denoised.shape == img.shape
    assert denoised.dtype == np.uint8


def test_enabled_module_entry_points_exist():
    kalman = cv2.KalmanFilter(2, 1)
    assert kalman.statePre.shape == (2, 1)

    qr_detector = cv2.QRCodeDetector()
    qr_detector.setEpsX(0.3)
    qr_detector.setEpsY(0.4)
    qr_detector.setUseAlignmentMarkers(True)

    stitcher = cv2.Stitcher.create()
    assert stitcher is not None

    blob = cv2.dnn.blobFromImage(np.ones((2, 2, 3), dtype=np.float32))
    assert blob.ndim == 4


def test_video_capture(tmp_path):
    video_path = str(tmp_path / "frames.avi")
    writer = cv2.VideoWriter(
        video_path, cv2.CAP_FFMPEG, cv2.VideoWriter_fourcc(*"MJPG"), 5.0, (32, 32)
    )
    assert writer.isOpened(), "Failed to open FFmpeg video writer"
    try:
        for value in (40, 120, 200):
            writer.write(np.full((32, 32, 3), value, dtype=np.uint8))
    finally:
        writer.release()

    cap = cv2.VideoCapture(video_path, cv2.CAP_FFMPEG)
    assert cap.isOpened(), "Failed to open generated video with FFmpeg"
    frames = 0
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            assert frame.shape == (32, 32, 3)
            assert frame.dtype == np.uint8
            frames += 1
    finally:
        cap.release()
    assert frames == 3
