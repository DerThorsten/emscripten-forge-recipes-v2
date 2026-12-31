#!/bin/bash
set -euo pipefail

move_dir_contents() {
    local src_dir="$1"
    local dst_dir="$2"

    if [ -d "${src_dir}" ]; then
        mv "${src_dir}"/* "${dst_dir}/" 2>/dev/null || true
        rmdir "${src_dir}" 2>/dev/null || true
    fi
}

rewrite_cmake_exports() {
    local expr="$1"

    find "${PREFIX}/lib/cmake/opencv5" -type f -name "*.cmake" \
        -exec sed -i "${expr}" {} + 2>/dev/null || true
}

mkdir -p _build
cd _build

TARGET_PYTHON_SITE_PACKAGES="${PREFIX}/lib/python${PY_VER}/site-packages"
TARGET_PYTHON_EXT_SUFFIX=$("${PYTHON}" -c 'import sysconfig; print(sysconfig.get_config_var("EXT_SUFFIX"))')
TARGET_PYTHON_LOADER_DIR="${TARGET_PYTHON_SITE_PACKAGES}/cv2/python-${PY_VER}"
BUILD_PYTHON="${BUILD_PREFIX}/bin/python"
TARGET_PYTHON_INCLUDE="${PREFIX}/include/python${PY_VER}"
TARGET_PYTHON_LIB="${PREFIX}/lib/libpython${PY_VER}.a"
TARGET_NUMPY_INCLUDE="${TARGET_PYTHON_SITE_PACKAGES}/numpy/_core/include"

export CFLAGS="${CFLAGS:-} $EM_FORGE_SIDE_MODULE_CFLAGS -sSUPPORT_LONGJMP=wasm -fwasm-exceptions"
# gapi uses std::atomic and std::back_inserter without their headers (emscripten 7 libc++)
export CXXFLAGS="${CXXFLAGS:-} $EM_FORGE_SIDE_MODULE_CFLAGS -sSUPPORT_LONGJMP=wasm -fwasm-exceptions -include atomic -include iterator"
export LDFLAGS="${LDFLAGS:-} $EM_FORGE_SIDE_MODULE_LDFLAGS -sSUPPORT_LONGJMP=wasm -fwasm-exceptions"

cmake_args=(
    -GNinja
    # every static library once on a link line: cmake names
    # libopencv_ptcloud.a twice for cv2, and wasm-ld then takes the same
    # object from both ("duplicate symbol: cv::integrateColorTsdfVolumeUnit")
    -DCMAKE_POLICY_DEFAULT_CMP0156=NEW
    -DCMAKE_BUILD_TYPE=Release
    -DCMAKE_INSTALL_PREFIX="${PREFIX}"
    -DCMAKE_INSTALL_LIBDIR=lib
    -DCMAKE_PREFIX_PATH="${PREFIX}"
    # find_package looks below this only: without it opencv finds neither
    # gdcm nor openjpeg and builds its bundled openjpeg
    -DCMAKE_FIND_ROOT_PATH="${PREFIX}"
    -DCMAKE_C_FLAGS_RELEASE="$CFLAGS"
    -DCMAKE_CXX_FLAGS_RELEASE="$CXXFLAGS"
    -DCMAKE_FIND_ROOT_PATH_MODE_LIBRARY=BOTH
    -DCMAKE_FIND_ROOT_PATH_MODE_INCLUDE=BOTH
    -DPython3_EXECUTABLE="${BUILD_PYTHON}"
    -DPython3_INCLUDE_DIR="${TARGET_PYTHON_INCLUDE}"
    -DPython3_INCLUDE_DIRS="${TARGET_PYTHON_INCLUDE}"
    -DPython3_LIBRARY="${TARGET_PYTHON_LIB}"
    -DPython3_LIBRARIES="${TARGET_PYTHON_LIB}"
    -DPYTHON3_EXECUTABLE="${BUILD_PYTHON}"
    -DPYTHON3_INCLUDE_DIR="${TARGET_PYTHON_INCLUDE}"
    -DPYTHON3_INCLUDE_PATH="${TARGET_PYTHON_INCLUDE}"
    -DPYTHON3_INCLUDE_DIRS="${TARGET_PYTHON_INCLUDE}"
    -DPYTHON3_LIBRARY="${TARGET_PYTHON_LIB}"
    -DPYTHON3_LIBRARIES="${TARGET_PYTHON_LIB}"
    -DPYTHON_DEFAULT_EXECUTABLE="${BUILD_PYTHON}"
    -DPython3_NumPy_INCLUDE_DIRS="${TARGET_NUMPY_INCLUDE}"
    -DPYTHON3_NUMPY_INCLUDE_DIR="${TARGET_NUMPY_INCLUDE}"
    -DPYTHON3_NUMPY_INCLUDE_DIRS="${TARGET_NUMPY_INCLUDE}"
    -DPYTHON3_PACKAGES_PATH="lib/python${PY_VER}/site-packages"
    -DPYTHON3_CVPY_SUFFIX="${TARGET_PYTHON_EXT_SUFFIX}"
    -DOPENCV_PYTHON_INSTALL_PATH="lib/python${PY_VER}/site-packages"
    -DOPENCV_PYTHON3_INSTALL_PATH="lib/python${PY_VER}/site-packages"
    -DOPENCV_PYTHON_SKIP_LINKER_EXCLUDE_LIBS=ON
    -DOPENCV_EXTRA_MODULES_PATH="../opencv_contrib/modules"
    -DBUILD_SHARED_LIBS=OFF
    -DENABLE_PIC=FALSE
    -DCPU_BASELINE=
    -DCPU_DISPATCH=
    -DCV_TRACE=OFF
    -DCV_ENABLE_INTRINSICS=ON
    -DENABLE_PRECOMPILED_HEADERS=OFF
)

cmake_args+=(
    -DWITH_LAPACK=ON
    -DWITH_FFMPEG=ON
    -DFFMPEG_INCLUDE_DIR="${PREFIX}/include"
    -DFFMPEG_LIBRARIES="${PREFIX}/lib/libavformat.a;${PREFIX}/lib/libavcodec.a;${PREFIX}/lib/libavutil.a;${PREFIX}/lib/libswscale.a;${PREFIX}/lib/libswresample.a;${PREFIX}/lib/libavfilter.a;${PREFIX}/lib/libavdevice.a"
    -DFFMPEG_LIBAVFORMAT="${PREFIX}/lib/libavformat.a"
    -DFFMPEG_LIBAVCODEC="${PREFIX}/lib/libavcodec.a"
    -DFFMPEG_LIBAVUTIL="${PREFIX}/lib/libavutil.a"
    -DFFMPEG_LIBSWSCALE="${PREFIX}/lib/libswscale.a"
    -DFFMPEG_LIBSWRESAMPLE="${PREFIX}/lib/libswresample.a"
    -DWITH_ITT=OFF
    -DWITH_IPP=OFF
    -DWITH_TBB=OFF
    -DWITH_PTHREADS_PF=OFF
    -DWITH_OPENMP=OFF
    -DWITH_OPENCL=OFF
    -DWITH_OPENGL=OFF
    -DWITH_1394=OFF
    -DWITH_GSTREAMER=OFF
    -DWITH_V4L=OFF
    -DWITH_DSHOW=OFF
    -DWITH_MSMF=OFF
    -DWITH_GTK=OFF
    -DWITH_QT=OFF
    -DWITH_WIN32UI=OFF
    -DWITH_VTK=OFF
    -DWITH_EIGEN=ON
    -DWITH_CUDA=OFF
    -DWITH_VULKAN=OFF
    -DWITH_OPENVX=OFF
    -DWITH_OPENNI=OFF
    -DWITH_OPENNI2=OFF
    -DWITH_GDAL=ON
    # opencv links only GDAL_LIBRARY: name what the static libgdal needs too
    -DGDAL_LIBRARY="${PREFIX}/lib/libgdal.a;${PREFIX}/lib/libgeos_c.a;${PREFIX}/lib/libgeos.a;${PREFIX}/lib/libproj.a;${PREFIX}/lib/libiconv.a;${PREFIX}/lib/libsqlite3.a"
    -DWITH_GDCM=ON
    -DWITH_GPHOTO2=OFF
    -DWITH_XIMEA=OFF
    -DWITH_UEYE=OFF
    -DWITH_ARAVIS=OFF
    -DWITH_PVAPI=OFF
    -DWITH_OBSENSOR=OFF
    -DWITH_CAROTENE=OFF
    -DWITH_FASTCV=OFF
    -DWITH_ARMPL=OFF
    -DWITH_OPENVINO=OFF
    -DWITH_WEBNN=OFF
    -DWITH_TIMVX=OFF
    -DWITH_CANN=OFF
    -DWITH_OPENEXR=OFF
    -DWITH_AVIF=OFF
    -DWITH_SPNG=OFF
    -DWITH_JPEGXL=OFF
    -DWITH_ZLIB_NG=OFF
    -DWITH_CLP=OFF
    -DWITH_QUIRC=OFF
    -DWITH_JASPER=OFF
    -DWITH_UNIFONT=OFF
    -DWITH_PROTOBUF=ON
    -DWITH_FLATBUFFERS=ON
    -DBUILD_PROTOBUF=ON
)

cmake_args+=(
    -DWITH_ZLIB=ON
    -DBUILD_ZLIB=OFF
    -DWITH_PNG=ON
    -DBUILD_PNG=OFF
    -DWITH_JPEG=ON
    -DBUILD_JPEG=OFF
    -DWITH_TIFF=ON
    -DBUILD_TIFF=OFF
    -DWITH_WEBP=ON
    # (libwebp.a needs libsharpyuv.a)
    -DWEBP_LIBRARY="${PREFIX}/lib/libwebp.a;${PREFIX}/lib/libsharpyuv.a"
    -DBUILD_WEBP=OFF
    -DWITH_OPENJPEG=ON
    -DBUILD_OPENJPEG=OFF
    -DOPJ_USE_THREAD=OFF
    -DWITH_IMGCODEC_GIF=ON
    -DWITH_IMGCODEC_HDR=ON
    -DWITH_IMGCODEC_PXM=ON
    -DWITH_IMGCODEC_PFM=ON
    -DWITH_IMGCODEC_SUNRASTER=ON
)

cmake_args+=(
    -DBUILD_opencv_core=ON
    -DBUILD_opencv_imgproc=ON
    -DBUILD_opencv_imgcodecs=ON
    -DBUILD_opencv_flann=ON
    -DBUILD_opencv_features=ON
    -DBUILD_opencv_3d=ON
    -DBUILD_opencv_photo=ON
    -DBUILD_opencv_python3=ON
    -DBUILD_opencv_dnn=ON
    -DBUILD_opencv_highgui=OFF
    -DBUILD_opencv_videoio=ON
    -DBUILD_opencv_video=ON
    -DBUILD_opencv_videostab=ON
    -DBUILD_opencv_shape=ON
    -DBUILD_opencv_stitching=ON
    -DBUILD_opencv_objdetect=ON
    -DBUILD_opencv_superres=OFF
    -DBUILD_opencv_ml=ON
    -DBUILD_opencv_gapi=ON
    -DBUILD_opencv_js=OFF
    -DBUILD_opencv_java=OFF
    -DBUILD_opencv_apps=OFF
)

cmake_args+=(
    -DBUILD_EXAMPLES=OFF
    -DBUILD_TESTS=OFF
    -DBUILD_PERF_TESTS=OFF
    -DBUILD_DOCS=OFF
    -DBUILD_PACKAGE=OFF
    -DOPENCV_ENABLE_NONFREE=OFF
    -DOPENCV_GENERATE_PKGCONFIG=OFF
    -DOPENCV_GENERATE_SETUPVARS=OFF
    -DOPENCV_ENABLE_MEMORY_SANITIZER=OFF
    -DOPENCV_DISABLE_FILESYSTEM_SUPPORT=OFF
    -DOPENCV_DISABLE_THREAD_SUPPORT=OFF
    -DENABLE_CONFIG_VERIFICATION=OFF
    ..
)

emcmake cmake "${cmake_args[@]}"

ninja install

move_dir_contents "${PREFIX}/include/opencv5" "${PREFIX}/include"
move_dir_contents "${PREFIX}/lib/opencv5/3rdparty" "${PREFIX}/lib"

if [ -d "${PREFIX}/lib/opencv5" ]; then
    mv "${PREFIX}/lib/opencv5"/libopencv_*.a "${PREFIX}/lib/" 2>/dev/null || true
    rmdir "${PREFIX}/lib/opencv5" 2>/dev/null || true
fi

if [ -d "${PREFIX}/lib/cmake/opencv5" ]; then
    rewrite_cmake_exports 's|/opencv5/|/|g'
    rewrite_cmake_exports 's|include/opencv5/|include/|g'
    rewrite_cmake_exports 's|/include/opencv5"|/include"|g'
    rewrite_cmake_exports 's|/lib/opencv5"|/lib"|g'
    rewrite_cmake_exports 's|/3rdparty/|/|g'
    rewrite_cmake_exports 's|-sSIDE_MODULE=1||g'
    rewrite_cmake_exports 's|-sSIDE_MODULE||g'
    rewrite_cmake_exports 's|SIDE_MODULE=1||g'
    rewrite_cmake_exports 's|libz\.so|libz.a|g'
    # the opencv libraries link the targets Eigen3::Eigen, gdcmMSFF and
    # openjp2: a program that links the static opencv needs them, with what
    # they link themselves
    cat >> "${PREFIX}/lib/cmake/opencv5/OpenCVConfig.cmake" <<'EOF'

include(CMakeFindDependencyMacro)
find_dependency(Eigen3)
find_dependency(GDCM)
find_dependency(OpenJPEG)
EOF
    rewrite_cmake_exports 's|lib/libavformat\.a|lib/libavformat.a;${_IMPORT_PREFIX}/lib/libavcodec.a;${_IMPORT_PREFIX}/lib/libavutil.a;${_IMPORT_PREFIX}/lib/libswscale.a;${_IMPORT_PREFIX}/lib/libswresample.a;${_IMPORT_PREFIX}/lib/libavfilter.a|g'
fi

if [ -d "${TARGET_PYTHON_SITE_PACKAGES}/cv2" ]; then
    find "${TARGET_PYTHON_SITE_PACKAGES}/cv2" -name '__pycache__' -prune -exec rm -rf {} + 2>/dev/null || true
fi

find "${PREFIX}" -name '*.la' -delete 2>/dev/null || true

# The cv2 module is a side module: the linker leaves undefined what it does
# not find, and the browser only complains when cv2 is imported. What it
# leaves undefined must come from python or emscripten, so nothing of it may
# be a symbol that a static library of the host env defines: that library is
# then missing in the link of cv2.
cv2_module="${TARGET_PYTHON_LOADER_DIR}/cv2${TARGET_PYTHON_EXT_SUFFIX}"
export LC_ALL=C
"${BUILD_PYTHON}" "${RECIPE_DIR}/wasm_imports.py" "${cv2_module}" | sort -u > cv2_undefined.txt
host_archives=$(find "${PREFIX}/lib" -maxdepth 1 -name '*.a' ! -name 'libpython*')
# (strong definitions only: T, D, B, R; an archive with a member that is no
# object makes llvm-nm fail after it listed the others)
{ llvm-nm -A -g --defined-only ${host_archives} 2>/dev/null || true; } \
    | awk '$(NF-1) ~ /^[TDBR]$/ {print $NF, $1}' | sort -u > host_defined.txt
join cv2_undefined.txt host_defined.txt > cv2_missing.txt
echo "cv2: $(wc -l < cv2_undefined.txt) undefined symbols, $(cut -d' ' -f1 cv2_missing.txt | sort -u | wc -l) of them defined in a static library of the host env"
if [ -s cv2_missing.txt ]; then
    echo "cv2 is not linked against (symbol, where it is defined):"
    head -n 100 cv2_missing.txt
    exit 1
fi

# the licenses of the libraries, for the output py-opencv
cp -r $PREFIX/share/licenses $SRC_DIR/library-licenses
