# Remove whitespace after '-s' in LDFLAGS
export LDFLAGS="$(echo "${LDFLAGS}" | sed -E 's/-s +/-s/g')"

# Use local flang-new-wrapper that does some arg mangling.
cp $RECIPE_DIR/flang-new-wrapper $BUILD_PREFIX/bin/flang-new-wrapper

export FC=$BUILD_PREFIX/bin/flang-new-wrapper

# Meson finds numpy_config via pkg_config and numpy.pc
export PKG_CONFIG_PATH=$PREFIX/lib/python$PY_VER/site-packages/numpy/_core/lib/pkgconfig

# pybind11 is in the build environment (header-only). Meson would ask
# pybind11-config, which also gives the include directory of the build
# environment's python (64 bit); a pkg-config file with only pybind11's own
# headers is found first.
mkdir -p "${SRC_DIR}/.pkgconfig"
${PYTHON} -c "
import pybind11
print('Name: pybind11')
print('Description: pybind11 headers')
print('Version: ' + pybind11.__version__)
print('Cflags: -I' + pybind11.get_include())
" > "${SRC_DIR}/.pkgconfig/pybind11.pc"
export PKG_CONFIG_PATH="${SRC_DIR}/.pkgconfig:${PKG_CONFIG_PATH}"

# Install runtime plus tests (Meson install_tag=tests). Tests are packaged
# as scipy-tests, not scipy; scipy.test() needs both packages.
${PYTHON} -m pip install . ${PIP_ARGS} --no-build-isolation \
    -Csetup-args="--cross-file=$MESON_CROSS_PYTHON_FILE" \
    -Csetup-args="-Dfortran_std=none" \
    -Csetup-args="-Duse-pythran=false" \
    -Cbuild-dir="_build" \
    -Ccompile-args="--verbose" \
    -Cinstall-args="--tags=runtime,python-runtime,devel,tests"

# the licenses of the static libraries, for the outputs (recipe.yaml): the
# libraries are not installed any more when an output is packaged
cp -r "${PREFIX}/share/licenses" "${SRC_DIR}/library-licenses"
