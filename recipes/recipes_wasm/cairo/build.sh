#!/bin/bash

set -ex

export CFLAGS="${CFLAGS} -DCAIRO_NO_MUTEX=1"

# lzo is GPL, and only the script interpreter would use it (not libcairo)
meson_config_args=(
    -Dlzo=disabled
    -Dfontconfig=enabled
    -Dfreetype=enabled
    -Dglib=disabled
    -Dpng=enabled
    -Dxlib=disabled
    -Dxlib-xcb=disabled
    -Dxcb=disabled
    -Dspectre=disabled
    -Dtests=disabled
)

meson setup builddir \
    ${MESON_ARGS} \
    "${meson_config_args[@]}" \
    --buildtype=release \
    --default-library=static \
    --prefer-static \
    --prefix=$PREFIX \
    --wrap-mode=nofallback \
    --cross-file=$MESON_CROSS_FILE

ninja -v -C builddir -j ${CPU_COUNT}
ninja -C builddir install -j ${CPU_COUNT}

mkdir -p "${PREFIX}/share/licenses/libcairo-static"
cp "${SRC_DIR}/COPYING" "${SRC_DIR}/COPYING-LGPL-2.1" "${SRC_DIR}/COPYING-MPL-1.1" \
    "${PREFIX}/share/licenses/libcairo-static/"
