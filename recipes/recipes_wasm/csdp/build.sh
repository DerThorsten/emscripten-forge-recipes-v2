#!/usr/bin/env bash
set -euxo pipefail

# HIDDENSTRLEN: our openblas takes the length of each string argument (size_t,
# at the end), and a wasm call has to have the exact signature (patches/0001).
# No OpenMP (upstream: -fopenmp -DUSEOPENMP): there is no OpenMP runtime for
# wasm yet, so CSDP runs in one thread in both flavors. No USESIGTERM: there
# are no signals.
WASM_CFLAGS="${CFLAGS:-} -I../include -Ofast -DBIT64 -DUSEGETTIME -DHIDDENSTRLEN"

# For the programs: read the problem from a file in emscripten's file system
# (Module.FS), growing memory, and a stack for LAPACK
WASM_LIBS="-L../lib -lsdp -L${PREFIX}/lib -lopenblas -lm \
    -sALLOW_MEMORY_GROWTH=1 -sSTACK_SIZE=5MB -sEXIT_RUNTIME=1 \
    -sFORCE_FILESYSTEM=1 -sEXPORTED_RUNTIME_METHODS=FS"

emmake make all \
    CC="emcc" \
    AR="emar" \
    CFLAGS="${WASM_CFLAGS}" \
    LIBS="${WASM_LIBS}"

mkdir -p "${PREFIX}/bin" "${PREFIX}/lib" "${PREFIX}/include/csdp"

cp lib/libsdp.a "${PREFIX}/lib/"
# in a folder of their own: they have names like index.h
cp include/*.h "${PREFIX}/include/csdp/"

for prog in solver/csdp theta/theta theta/graphtoprob theta/complement theta/rand_graph; do
    cp "${prog}" "${PREFIX}/bin/"
    cp "${prog}.wasm" "${PREFIX}/bin/"
done

mkdir -p "${PREFIX}/share/licenses/libcsdp-static"
cp "${SRC_DIR}/LICENSE" "${PREFIX}/share/licenses/libcsdp-static/"
