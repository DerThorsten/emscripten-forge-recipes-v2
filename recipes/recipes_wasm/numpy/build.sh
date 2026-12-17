#!/bin/bash

echo "PYTHON"

rm -r -f branding

# openblas when the host env has it (recipe.yaml: not yet, and never in the
# threaded flavor: flang + libflang-rt would need shared-memory builds too);
# otherwise numpy's bundled BLAS / LAPACK fallbacks.
if [[ -f "${PREFIX}/lib/pkgconfig/openblas.pc" ]]; then
    BLAS=openblas
    ALLOW_NOBLAS=false
else
    BLAS=none
    ALLOW_NOBLAS=true
fi

if [[ "${BLAS}" == "openblas" ]]; then
# Prefer the relocatable openblas.pc shipped by the openblas package.
export PKG_CONFIG_PATH="${PREFIX}/lib/pkgconfig${PKG_CONFIG_PATH:+:${PKG_CONFIG_PATH}}"

# NumPy tries dependency('scipy-openblas', method: 'pkg-config') before
# dependency('openblas'). That name is not registered in Meson's BLAS
# factory, so it avoids wasm-ld-breaking void dgemm_() symbol probes.
# OpenBLAS only ships openblas.pc; provide a build-local alias derived
# from it (rewrite prefix to $PREFIX — pcfiledir would be wrong here).
PKGCONFIG_DIR="${SRC_DIR}/.emscripten-pkgconfig"
mkdir -p "${PKGCONFIG_DIR}"
sed -e "s|^prefix=.*|prefix=${PREFIX}|" \
    -e 's/^Name: .*/Name: scipy-openblas/' \
    "${PREFIX}/lib/pkgconfig/openblas.pc" \
    > "${PKGCONFIG_DIR}/scipy-openblas.pc"
export PKG_CONFIG_PATH="${PKGCONFIG_DIR}:${PKG_CONFIG_PATH}"

# Fail early if OpenBLAS is not usable from pkg-config.
pkg-config --exists --print-errors openblas
pkg-config --exists --print-errors scipy-openblas
pkg-config --cflags --libs openblas
test -f "${PREFIX}/include/cblas.h"
test -f "${PREFIX}/lib/libopenblas.so"
fi

export CFLAGS="$CFLAGS -Wno-return-type -Wno-implicit-function-declaration -msimd128 -fwasm-exceptions -s SUPPORT_LONGJMP"
export LDFLAGS="$LDFLAGS  -fwasm-exceptions -s SUPPORT_LONGJMP"

cp $RECIPE_DIR/config/config.h.in numpy/_core/config.h.in

# replace -fexceptions with -fwasm-exceptions in numpy/_core
# (python, not `sed -i`: that differs between linux and macOS)
python -c "
import pathlib
p = pathlib.Path('numpy/_core/meson.build')
p.write_text(p.read_text().replace('-fexceptions', '-fwasm-exceptions'))
"

MESON_ARGS="-Dhave_backtrace=false" ${PYTHON} -m pip install . -vvv --no-deps --no-build-isolation \
    -Csetup-args="-Dblas=${BLAS}" \
    -Csetup-args="-Dlapack=${BLAS}" \
    -Csetup-args="-Dallow-noblas=${ALLOW_NOBLAS}" \
    -Csetup-args="--cross-file=$MESON_CROSS_PYTHON_FILE" \
    -Cinstall-args="--tags=runtime,python-runtime,tests,devel"
