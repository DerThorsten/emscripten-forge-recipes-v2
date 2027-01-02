# opencv

## Known issues

- **opencv** (build 7 with our gdcm and openjpeg):
  `imencode` / `imdecode` of JPEG 2000 and DICOM fail (no temporary files on
  emscripten; files work); the DICOM reader fails for images that are not
  square; OpenJPEG refuses very small images.

## Changes

- **opencv**: `libopencv-static` installs its license into
  `share/licenses/libopencv-static`, so that packages linked with it can ship
  it. `py-opencv` ships the licenses of the static libraries it is linked
  with (`license_file`); the staging script saves them in
  `library-licenses`, because the outputs do not have the staging host.
- **opencv**: `-include atomic` (gapi's `gasync_context.hpp`:
  `no template named 'atomic' in namespace 'std'`).
- **opencv**: also `-include iterator` (`std::back_inserter` in gapi's `infer/ie.hpp`).
- **opencv**, the cv2 module (cmake links it; the `em++` relink at the end of
  `build.sh` never ran and is removed):
  - cv2 failed to load with `undefined symbol 'sqlite3_bind_blob'`: opencv
    links only `GDAL_LIBRARY` (`libgdal.a`), not what the static gdal needs.
    `GDAL_LIBRARY` now also names geos, proj, iconv and sqlite, and
    `WEBP_LIBRARY` names `libsharpyuv.a` (undefined next: `SharpYuvInit`).
    The `sed` lines that added these to the installed cmake files are gone.
    (`libsqlite-static` in host changed nothing: it was there already, as a
    dependency of `libgdal-core-static`.)
  - `duplicate symbol: cv::integrateColorTsdfVolumeUnit`: one object, taken
    twice. cmake names `libopencv_ptcloud.a` twice on the link line and
    wasm-ld takes `color_tsdf_functions.cpp.o` from both. Fixed with cmake
    policy CMP0156 (every static library once);
    `-Wl,--allow-multiple-definition` is removed again.
  - `pkg-config` in build: opencv finds ffmpeg with it only. The linux
    runners have one outside the build env; on a Mac opencv was built
    without ffmpeg.
  - `build.sh` now fails when cv2 leaves a symbol undefined that a static
    library of the host env defines (`wasm_imports.py` lists what a linked
    side module imports and does not export; `llvm-nm -u` shows nothing).
  - New test: no parallel framework, `cv2.getNumThreads() == 1`
    (`WITH_PTHREADS_PF=OFF`, also in the threads flavor).
- **opencv** (build 7) uses our gdcm and openjpeg. It found neither (`GDCM:
  NO`, `JPEG 2000: build`, its bundled openjpeg): `build.sh` set no
  `CMAKE_FIND_ROOT_PATH`, so `find_package` did not look in `$PREFIX`.
  - `-DCMAKE_FIND_ROOT_PATH=$PREFIX`. The configure summary then differs in
    `GDCM: YES (3.2.11)`, `JPEG 2000: OpenJPEG (ver 2.5.4)`, no bundled
    `libopenjp2`, and two things found as cmake targets now instead of as
    paths: libtiff and `Eigen3::Eigen`. Nothing else changed.
  - `OpenCVConfig.cmake` now looks for Eigen3, GDCM and OpenJPEG
    (`find_dependency`): the installed opencv targets name `Eigen3::Eigen`,
    `gdcmMSFF` and `openjp2`, and a program that links the static opencv
    needs them with their own dependencies. `lib/liblibopenjp2.a` is gone.
  - The C++ test passes `${CMAKE_ARGS}` (for the above), needs cmake 3.29
    (policy CMP0156) in place of `-Wl,--allow-multiple-definition` (without
    either: `duplicate symbol: cv::imread`, the same cause as for cv2), and
    memory may grow (the 32 MB were too small).
  - Tests, C++ and Python: the build information must say `GDCM: YES`,
    `JPEG 2000: OpenJPEG` and name `libgdal.a` (it only had to contain the
    words "GDAL" and "GDCM"); a DICOM file is read (gdcm), a JPEG 2000 file
    written and read (openjpeg), an ESRI ASCII grid read (only gdal can).
  - Seen while testing, not changed: `imencode` / `imdecode` of JPEG 2000
    and DICOM fail ("File system support is disabled"; opencv has no
    `cv::tempfile` on emscripten), files work. opencv's DICOM decoder mixes
    up width and height: only square images load.
- **opencv** 5.1.0 (version update, 2026-12-26): `libopencv` now has
  `lib/liblibharfbuzz.a`. Since 5.1 `putText` and `getTextSize` draw with
  HarfBuzz (hb-raster) and opencv builds its own small subset of it (14.2.1,
  `HB_TINY`) when no system one with that API is found; the exported cmake
  targets name the library, so the test of `libopencv` failed without it.
  `harfbuzz-static` of the channel is not used: it is built with
  `-Draster=disabled`. `WITH_HARFBUZZ=OFF` was not an option, both functions
  would only raise an error. A program that links `libopencv` and
  `harfbuzz-static` has the `hb_*` symbols twice (not tried). Both tests draw
  a text now. Threading is as before: no parallel framework in either flavor.
  Build 2 (tests only): `test_pyopencv.py` run as `pytester --pool 4 8/4`
  also asserts the first import of `cv2` and a blur and resize in a Python
  thread, that `setNumThreads(64)` changes nothing (`getNumThreads()` stays
  1) and that no thread is taken.
- **opencv**: `python` in build and host of the staging output
  (cross-python: "Version mismatch: host=3.14, build=3.15").
- **opencv**: the output `libopencv` is named `libopencv-static` (it has only
  static libraries). `py-opencv` and `opencv` keep their names.
- License of `py-opencv`: also GPL-3.0-or-later (`ffmpeg-static`, built with
  `--enable-gpl --enable-version3`), GPL-2.0-or-later (`x264-static`),
  LGPL-2.1-only (`geos-static`) and LGPL-2.1-or-later (`libiconv-static`),
  which are linked in. So the package as a whole is under the GPL.
