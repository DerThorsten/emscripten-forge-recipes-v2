#!/bin/bash

set -eux

if [ -z "$TARGET_TRIPLE" ]; then
    echo "TARGET_TRIPLE is not set"
    exit 1
fi

# Skip non-working checks
export r_cv_header_zlib_h=yes
export r_cv_have_bzlib=yes
export r_cv_have_lzma=yes
export r_cv_have_pcre2utf=yes
export r_cv_size_max=yes
export r_cv_has_pangocairo=no # Fails locally, problem with pkg-config
export r_cv_func_log1p_works=yes # Skipped when cross-compiling

# Not supported
export ac_cv_have_decl_getrusage=no
export ac_cv_have_decl_getrlimit=no
export ac_cv_have_decl_sigaltstack=no
export ac_cv_have_decl_wcsftime=no
export ac_cv_have_decl_umask=no
export ac_cv_have_decl_sched_getaffinity=no
export ac_cv_have_decl_sched_setaffinity=no

# TODO: review. SIDE_MODULE is no longer used
# SIDE_MODULE + pthread is experimental, and pthread_kill is not implemented
export r_cv_search_pthread_kill=no

# Otherwise set to .not_implemented and cannot be used
export SHLIB_EXT=".so"

export CONFIG_ARGS="--enable-R-static-lib \
--without-readline  \
--without-x \
--with-static-cairo \
--enable-java=no \
--enable-R-profiling=no \
--enable-byte-compiled-packages=no \
--disable-openmp \
--disable-nls \
--with-internal-tzcode \
--with-libdeflate-compression=no \
--with-recommended-packages=no"

# No PDF manuals, also when the machine that builds has TeX installed.
export ac_cv_path_TEX= ac_cv_path_PDFTEX= ac_cv_path_PDFLATEX=

#-------------------------------------------------------------------------------
# LINUX BUILD
#-------------------------------------------------------------------------------
# Building R for Linux so that we can use the R and Rscript binaries to build
# the R internal modules for WebAssembly.

mkdir -p _build_linux
pushd _build_linux
(
    export PKG_CONFIG_PATH=$BUILD_PREFIX/lib/pkgconfig
    export PREFIX=$BUILD_PREFIX
    # Ensure conda's build tools shadow system ones (PATH may not be set up
    # correctly in the rattler-build cache context).
    export PATH="$BUILD_PREFIX/bin:$PATH"
    if [[ "$(uname)" == "Darwin" ]]; then
        # (by path: the clang in the build environment is emscripten's,
        # which only makes wasm)
        export CC=/usr/bin/clang
        export CXX=/usr/bin/clang++
        export FC=gfortran
        unset FCLIBS  # (set for flang by the wasm Fortran compiler package)
        # (no macOS graphics device in this R: it only runs during the build)
        NATIVE_CONFIG_ARGS="--without-aqua"
    else
        # (gfortran as on macOS: the flang in the build environment is ours,
        # for wasm, and has no runtime library for Linux)
        export CC=gcc
        export CXX=g++
        export FC=gfortran
        unset FCLIBS
    fi
    export CPPFLAGS="-I$BUILD_PREFIX/include"
    # (rpath: so that what is built here finds libgfortran etc. when it runs)
    export LDFLAGS="-L$BUILD_PREFIX/lib -Wl,-rpath,$BUILD_PREFIX/lib"
    if [[ "$(uname)" == "Darwin" ]]; then
        # (room for the full library paths written in after the build)
        export LDFLAGS="$LDFLAGS -Wl,-headerpad_max_install_names"
    fi
    export FC_LEN_T=size_t
    export LINUX_BUILD_DIR=$(pwd)

    unset CROSS_COMPILING
    unset FFLAGS
    unset FPICFLAGS

    ../configure \
        --prefix=$BUILD_PREFIX \
        $CONFIG_ARGS ${NATIVE_CONFIG_ARGS:-}

    make -j${CPU_COUNT}
    # No need to install, we just need the R binary

    if [[ "$(uname)" == "Darwin" ]]; then
        # The wasm build starts this R binary directly and names its library
        # folder in LD_LIBRARY_PATH, which macOS does not read: write the
        # full path of R's own libraries into everything that loads them.
        find . "(" -name "*.so" -o -name "*.dylib" -o -path "./bin/exec/R" ")" -type f \
            -exec install_name_tool \
            -change libR.dylib "$LINUX_BUILD_DIR/lib/libR.dylib" \
            -change libRblas.dylib "$LINUX_BUILD_DIR/lib/libRblas.dylib" \
            -change libRlapack.dylib "$LINUX_BUILD_DIR/lib/libRlapack.dylib" {} ";"
    fi
)
popd

#-------------------------------------------------------------------------------
# WASM BUILD
#-------------------------------------------------------------------------------
# Building R for WebAssembly using the R binary from the Linux build.

mkdir -p _build_wasm
pushd _build_wasm
(
    cp $RECIPE_DIR/config.site .

    # system() with R's environment and working directory under node: a
    # JS library linked into R (MAIN_LDFLAGS in config.site). In the prefix,
    # so that the path in etc/Makeconf stays valid.
    mkdir -p $PREFIX/lib/R/share/emscripten
    cp $RECIPE_DIR/host-programs.js $PREFIX/lib/R/share/emscripten/

    export CROSS_COMPILING="true"
    export R_EXECUTABLE=$(realpath ..)/_build_linux/bin/exec/R # binary not shell wrapper
    export R_SCRIPT_EXECUTABLE=$(realpath ..)/_build_linux/bin/Rscript
    export LINUX_BUILD_DIR=$(realpath ..)/_build_linux
    export WASM_BUILD_DIR=$(pwd)

    # cairo's probe can't link-run under wasm; force it onto the FreeType path.
    export r_cv_cairo_works=yes
    export PKG_CONFIG_PATH="$PREFIX/lib/pkgconfig:${PKG_CONFIG_PATH:-}"
    export CAIRO_CFLAGS="-I$PREFIX/include/cairo -I$PREFIX/include"
    export CAIRO_LIBS="-L$PREFIX/lib -lcairo -lfreetype -lfontconfig"
    export CPPFLAGS="${CPPFLAGS:-} -I$PREFIX/include -I$PREFIX/include/cairo"

    # NOTE: the host and build systems are explicitly set to enable the cross-
    # compiling options even though it's not fully supported.
    # Otherwise, it assumes it's not cross-compiling.
    emconfigure ../configure \
        --prefix=$PREFIX    \
        --build="x86_64-conda-linux-gnu" \
        --host=$TARGET_TRIPLE \
        --enable-R-shlib \
        $CONFIG_ARGS

    emmake make -j${CPU_COUNT}

    $RECIPE_DIR/cross_libraries.sh --restore $(pwd)

    emmake make install
)
popd

#-------------------------------------------------------------------------------
# R AS A PROGRAM (node)
#-------------------------------------------------------------------------------
# bin/R starts node with Rnode.js (patch 0018): R then works on the files of
# the machine and starts its programs, which is what `R CMD INSTALL` needs.
# The wasm Rscript cannot start R (no exec); a script takes its place.
cp "$RECIPE_DIR/Rnode.js" "$PREFIX/lib/R/bin/Rnode.js"
rm -f "$PREFIX/lib/R/bin/Rscript.wasm"
cp "$RECIPE_DIR/Rscript" "$PREFIX/lib/R/bin/Rscript"
cp "$RECIPE_DIR/Rscript" "$PREFIX/bin/Rscript"
chmod +x "$PREFIX/lib/R/bin/Rscript" "$PREFIX/bin/Rscript"

#-------------------------------------------------------------------------------
# FONTS
#-------------------------------------------------------------------------------
install -Dm644 "$RECIPE_DIR/fonts.conf" "$PREFIX/lib/R/etc/fonts.conf"

# ${R_HOME} must be in direct position: R's Renviron won't expand it in a default.
echo 'FONTCONFIG_FILE=${R_HOME}/etc/fonts.conf' >> "$PREFIX/lib/R/etc/Renviron"

# Licenses of the static libraries: the output does not have this host environment
cp -r "$PREFIX/share/licenses" library-licenses
