#!/bin/bash
set -ex

# pybind11 is in the build environment (header-only). Meson would ask
# pybind11-config, which also gives the include directory of the build
# environment's python; a pkg-config file with only pybind11's own headers
# is found first.
mkdir -p "${SRC_DIR}/.pkgconfig"
${PYTHON} -c "
import pybind11
print('Name: pybind11')
print('Description: pybind11 headers')
print('Version: ' + pybind11.__version__)
print('Cflags: -I' + pybind11.get_include())
" > "${SRC_DIR}/.pkgconfig/pybind11.pc"
export PKG_CONFIG_PATH="${SRC_DIR}/.pkgconfig:${PKG_CONFIG_PATH}"

# mpl expects lib/libqhull_r.a and not lib/libqhullstatic_r.a
cp $PREFIX/lib/libqhullstatic_r.a $PREFIX/lib/libqhull_r.a
${PYTHON} -m pip install . ${PIP_ARGS} --no-build-isolation \
    -Csetup-args="--cross-file=$MESON_CROSS_PYTHON_FILE" \
    -Csetup-args="-Dsystem-freetype=true" \
    -Csetup-args="-Dsystem-libraqm=true" \
    -Csetup-args="-Dsystem-qhull=true" \
    -Csetup-args="-Dmacosx=false" \
    -Ccompile-args="-v" \
    -Cbuilddir=builddir

export MATPLOTLIB_LOCATION=$PREFIX/lib/python$PY_VER/site-packages/matplotlib

# Pre-built font cache
cp $RECIPE_DIR/src/fontlist.json $MATPLOTLIB_LOCATION/
cp $RECIPE_DIR/src/Humor-Sans-1.0.ttf $MATPLOTLIB_LOCATION/mpl-data/fonts/ttf/Humor-Sans.ttf

# Save space by removing unneeded code
rm -rf $MATPLOTLIB_LOCATION/backends/qt_editor
rm -rf $MATPLOTLIB_LOCATION/backends/web_backend
rm -rf $MATPLOTLIB_LOCATION/sphinxext

# remove the copied qhull static library to save space
rm -f $PREFIX/lib/libqhull_r.a
