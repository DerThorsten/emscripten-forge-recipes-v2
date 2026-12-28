#!/usr/bin/env bash
set -euxo pipefail

# macaulay2 or macaulay2-vanilla
WEB_DIR="${PREFIX}/bin/${PKG_NAME}"

M2_DIR="${SRC_DIR}/M2"
cd "${M2_DIR}/BUILD/build"

# Stands in for libgc, see gc_malloc.c
emcc ${CFLAGS:-} -O2 -I"${PREFIX}/include" -c "${RECIPE_DIR}/gc_malloc.c" -o gc_malloc.o
emar rcs libgc_malloc.a gc_malloc.o

# fflas-ffpack.pc names openblas, a shared library; M2-binary is one wasm file
# with the static reference BLAS
mkdir -p pkgconfig
sed -e 's/-lopenblas/-lcblas -lblas/' -e "s|\${pcfiledir}|${PREFIX}/lib/pkgconfig|" \
  "${PREFIX}/lib/pkgconfig/fflas-ffpack.pc" > pkgconfig/fflas-ffpack.pc
grep -F -- '-lcblas -lblas' pkgconfig/fflas-ffpack.pc
export PKG_CONFIG_PATH="${PWD}/pkgconfig:${PREFIX}/lib/pkgconfig"
export EM_PKG_CONFIG_PATH="${PKG_CONFIG_PATH}"

# Stand-ins for programs that cmake, and packages as they load, ask for their
# version only
mkdir -p fake-bin
printf '#!/bin/sh\ncase "$1" in --version) echo "Normaliz 3.11.1";; esac\n' > fake-bin/normaliz
printf '#!/bin/sh\ncase "$1" in -V) echo "0.9.0";; esac\n' > fake-bin/msolve
printf '#!/bin/sh\nexit 0\n' > fake-bin/dreadnaut
chmod +x fake-bin/*

# The documentation of Macaulay2Doc takes about 4.8 GB in wasm64 (2.9 GB in
# wasm32): memory is only freed where Macaulay2 frees it itself.
MAXIMUM_MEMORY=4gb
if [[ "${target_platform}" == "emscripten-wasm64" ]]; then
  MAXIMUM_MEMORY=8gb
fi

# GFTABLESDIR: factory's tables, from singular-data
# HAVE_FFI_CALL: cmake's test program is so small that emscripten's stack
# functions, which libffi's JavaScript needs, are not linked
emcmake cmake ${CMAKE_ARGS} -S ../.. -B . \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH="${PREFIX}" \
  -DCMAKE_FIND_ROOT_PATH="${PREFIX}" \
  -DM2_EMSCRIPTEN_MAXIMUM_MEMORY="${MAXIMUM_MEMORY}" \
  -DM2_EMSCRIPTEN_RUNTIME_BUNDLE=OFF \
  -DBDWGC_FOUND=TRUE \
  -DBDWGC_INCLUDE_DIR="${PREFIX}/include" \
  -DBDWGC_LIBRARIES="${PWD}/libgc_malloc.a" \
  -DGFTABLESDIR="${PREFIX}/share/factory" \
  -DHAVE_FFI_CALL=TRUE \
  -DBLA_VENDOR=Generic \
  -DBLAS_LIBRARIES="${PREFIX}/lib/libcblas.a;${PREFIX}/lib/libblas.a" \
  -DLAPACK_LIBRARIES="${PREFIX}/lib/liblapack.a;${PREFIX}/lib/libcblas.a;${PREFIX}/lib/libblas.a;${PREFIX}/lib/libflang_rt.runtime.a" \
  -DBoost_NO_BOOST_CMAKE=ON \
  -DWITH_OMP=OFF \
  -DCMAKE_DISABLE_FIND_PACKAGE_OpenMP=ON \
  -DWITH_PYTHON=OFF \
  -DCMAKE_DISABLE_FIND_PACKAGE_LATEX=ON \
  -DCHECK_LIBRARY_COMPATIBILITY=OFF \
  -DNAUTY_EXECUTABLE="${PWD}/fake-bin/dreadnaut" \
  -DNAUTY_INCLUDE_DIR="${PREFIX}/include" \
  -DNAUTY_LIBRARIES="${PREFIX}/lib/libnauty.a" \
  -DNAUTY_VERSION_OK=ON \
  -DNORMALIZ_EXECUTABLE="${PWD}/fake-bin/normaliz" \
  -DBUILD_NATIVE=OFF

make build-libraries
make -j"${CPU_COUNT}" M2-binary
make M2-core

# Help databases. Without them, help loads the documentation from the package
# sources at run time, which fails in the browser. For each package, write
# the raw documentation database that installPackage would write (the
# examples run when help shows them, and no HTML is made), in the layout of
# /m2: lib/Macaulay2/PKG/cache/rawdocumentation-dcba-4.db, plus the directory
# share/doc/Macaulay2/PKG/, without which help ignores the database. gdbm
# files depend on the architecture, so this M2 makes them, in node.
M2_BINARY_DIR="$(dirname "$(find "${PWD}/usr-dist" -type f -path '*/bin/M2-binary.js' -print -quit)")"
printf '#!/bin/sh\nexec node --max-old-space-size=4096 "$(dirname "$0")/M2-binary.js" "$@"\n' > "${M2_BINARY_DIR}/M2-binary"
chmod +x "${M2_BINARY_DIR}/M2-binary"
cp fake-bin/normaliz fake-bin/msolve "${M2_BINARY_DIR}/"

# These need dynamic linking (libffi), which this build does not have, to load.
NO_HELP_DATABASE=" ForeignFunctions RInterface Padic "
FAILED=""
while IFS= read -r package; do
  if ! "${M2_BINARY_DIR}/M2" --webapp -q --stop --silent --no-preload --no-threads \
       -e "PKG = \"${package}\"; PREFIX = \"${PWD}/usr-dist/common/\"" \
       "${RECIPE_DIR}/help-database.m2" -e "exit 0" > "help-database-${package}.log" 2>&1; then
    echo "no help database for ${package}:"
    tail -n 20 "help-database-${package}.log"
    [[ "${NO_HELP_DATABASE}" == *" ${package} "* ]] || FAILED="${FAILED} ${package}"
  fi
done < <(grep -v '^#' "${M2_DIR}/Macaulay2/packages/=distributed-packages" | grep -v '^[[:space:]]*$')
if [[ -n "${FAILED}" ]]; then
  echo "ERROR: failed to write the help databases of:${FAILED}" >&2
  exit 1
fi

# All packages go into M2.data, which is mounted at /m2
cp -R "${M2_DIR}"/Macaulay2/packages/* usr-dist/common/share/Macaulay2/
find usr-dist/common/share/Macaulay2 -maxdepth 1 \( -name 'CMakeLists.txt' -o -name 'Makefile*' \) -delete
mkdir -p usr-dist/common/bin "${WEB_DIR}"
touch usr-dist/common/bin/M2

EMSCRIPTEN_DIR="$(dirname "$(readlink -f "$(command -v emcc)")")"
python3 "${EMSCRIPTEN_DIR}/tools/file_packager.py" "${WEB_DIR}/M2.data" \
  --preload "${PWD}/usr-dist/common@/m2" \
  --js-output="${WEB_DIR}/M2.data.js"

# Link again, for a page: with its own file system instead of node's
rm "${M2_BINARY_DIR}/M2-binary.js" "${M2_BINARY_DIR}/M2-binary.wasm"
emcmake cmake ${CMAKE_ARGS} -S ../.. -B . -DM2_EMSCRIPTEN_RUNTIME_BUNDLE=ON
make M2-binary

cp "${M2_BINARY_DIR}/M2-binary.js" "${M2_BINARY_DIR}/M2-binary.wasm" "${WEB_DIR}/"
cp -R "${SRC_DIR}"/web/* "${WEB_DIR}/"
cp "${RECIPE_DIR}/M2-worker.js" "${WEB_DIR}/"
