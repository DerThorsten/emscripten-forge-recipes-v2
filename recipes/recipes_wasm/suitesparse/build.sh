#!/usr/bin/env bash
set -euxo pipefail

# (for the one program, suitesparse_mongoose) With threads the memory is
# imported, and emcc refuses INITIAL_HEAP then.
if [ -n "${EM_FORGE_THREADS:-}" ]; then
    INITIAL="-s INITIAL_MEMORY=512mb"
else
    INITIAL="-s INITIAL_HEAP=512mb"
fi
export LDFLAGS="${LDFLAGS:-} ${INITIAL} -s ALLOW_MEMORY_GROWTH=1 -s MAXIMUM_MEMORY=4GB"

emcmake cmake . \
    -DCMAKE_INSTALL_PREFIX="${PREFIX}" \
    -DCMAKE_PREFIX_PATH="${PREFIX}" \
    -DCMAKE_C_FLAGS="${CFLAGS:-}" \
    -DCMAKE_CXX_FLAGS="${CXXFLAGS:-}" \
    -DCMAKE_EXE_LINKER_FLAGS="${LDFLAGS:-}" \
    -DCMAKE_SHARED_LINKER_FLAGS="${LDFLAGS:-}" \
    -DBUILD_SHARED_LIBS=OFF \
    -DBUILD_STATIC_LIBS=ON \
    -DSUITESPARSE_USE_FORTRAN=OFF \
    -DSUITESPARSE_USE_CUDA=OFF \
    -DSUITESPARSE_USE_OPENMP=OFF \
    -DSUITESPARSE_USE_PYTHON=OFF \
    -DSUITESPARSE_DEMOS=OFF \
    -DBUILD_TESTING=OFF \
    -DBLAS_FOUND=TRUE \
    -DLAPACK_FOUND=TRUE \
    -DBLAS_LIBRARIES="${PREFIX}/lib/libblas.a" \
    -DLAPACK_LIBRARIES="${PREFIX}/lib/liblapack.a" \
    -DBLA_VENDOR=Generic \
    -DSUITESPARSE_ENABLE_PROJECTS="suitesparse_config;mongoose;amd;btf;camd;ccolamd;colamd;cholmod;cxsparse;ldl;klu;umfpack;paru;rbio;spqr;spex"

emmake make -j"${CPU_COUNT:-8}"
emmake make install

# `install(TARGETS ...)` only installs the .js wrapper that Emscripten produces
# for an executable, so copy the matching .wasm next to it. Without this
# bin/suitesparse_mongoose cannot run.
find . -name 'suitesparse_mongoose.wasm' -exec cp {} "${PREFIX}/bin/" \;

# The license of each package, for the packages these libraries are linked
# into: install_license <package> <file in the source> [<installed name>]
install_license() {
    mkdir -p "${PREFIX}/share/licenses/$1"
    cp "${SRC_DIR}/$2" "${PREFIX}/share/licenses/$1/${3:-$(basename "$2")}"
}
install_license libsuitesparseconfig-static LICENSE.txt
install_license libamd-static AMD/Doc/License.txt
install_license libbtf-static BTF/Doc/License.txt
install_license libcamd-static CAMD/Doc/License.txt
install_license libccolamd-static CCOLAMD/Doc/License.txt
install_license libcolamd-static COLAMD/Doc/License.txt
install_license libcholmod-static CHOLMOD/Doc/License.txt
install_license libcholmod-static CHOLMOD/SuiteSparse_metis/LICENSE.txt SuiteSparse_metis-LICENSE.txt
install_license libcxsparse-static CXSparse/Doc/License.txt
install_license libklu-static KLU/Doc/License.txt
install_license libldl-static LDL/Doc/License.txt
install_license libumfpack-static UMFPACK/Doc/License.txt
install_license libparu-static ParU/LICENSE.txt
install_license librbio-static RBio/Doc/License.txt
install_license libspex-static SPEX/LICENSE.txt
install_license libspqr-static SPQR/Doc/License.txt
install_license suitesparse-mongoose-static Mongoose/Doc/License.txt
