#!/usr/bin/env bash

set -eux

unset EXCEPTION_HANDLING_FLAGS
unset EMCC_CFLAGS
# the threads flavor (emscripten-mt) passes -pthread in EMCC_CFLAGS: keep it
if [[ -n "${EM_FORGE_THREADS:-}" ]]; then
    export EMCC_CFLAGS="-pthread"
fi
BASEDIR="$(pwd)"

# GASMAN finds live objects by scanning the C stack, but wasm keeps locals off
# it. wasm32: Binaryen's --spill-pointers pass (at link time) writes every
# pointer live across a call to the stack; then there are no registers to
# scan, and emscripten_scan_registers (only there with Asyncify) is not
# called. --profiling-funcs keeps the name section, where the pass finds the
# stack pointer. A program that links libgap.a must link with the pass too.
# wasm64: the pass aborts in Binaryen 7.0.5 ("unhandled pointerType"), so
# Asyncify (which spills the locals in emscripten_scan_registers) stays there.
if [[ "${target_platform}" == "emscripten-wasm32" ]]; then
    sed -i.bak '/emscripten_scan_registers(ScanRange);/d' src/gasman.c
    rm -f src/gasman.c.bak
    GC_LDFLAGS="-sBINARYEN_EXTRA_PASSES=--spill-pointers --profiling-funcs"
else
    GC_LDFLAGS="-s ASYNCIFY=1 -sASYNCIFY_STACK_SIZE=16mb"
fi

if ! command -v emmake &> /dev/null; then
    echo Please install, and source, emscripten
    echo This script was tested with version 3.1.23
    echo See https://emscripten.org/docs/getting_started/downloads.html for install instructions
    exit 1
fi;

# Build the configure script if this is a fresh git checkout
if [[ ! -f ./configure ]]; then
    ./autogen.sh
fi

# First build a standard GAP install, for some files
# we will need during building
rm -f src/c_oper1.c src/c_type1.c src/ffdata.c src/ffdata.h
(
    mkdir -p native-build
    cd native-build
    if [[ ! -f config.status ]]; then
        # Isolate the native build from conda's emscripten environment variables
        export CC="${CC_FOR_BUILD:-gcc}"
        export CXX="${CXX_FOR_BUILD:-g++}"
        export CFLAGS=""
        export CXXFLAGS=""
        export LDFLAGS=""
        export CPPFLAGS=""
        
        ../configure
    fi
    make -j8
)

# There are two problems with building GAP
# 1) GAP builds some executables (ffgen and gap-nocomp), which it wants to
#    execute while building. We get these files from 'native-build'.
# 2) 'configure' gets confused by some of the LDFLAGS we need, so we have to pass
#     them in to 'make'
#
# These options are:
# GC_LDFLAGS -- so that GASMAN sees all pointers (see above)
# Note we could use 'ALLOW_MEMORY_GROWTH', both we don't currently, we instead set
# a big memory window.
# -O2 : Some optimisation
# EXEEXT=.html -- this is actually a GAP makefile option, it lets us make the
# output 'gap.html', which makes emscripten output a html page we can load
# --pre-js lazy_fs.js : Prepend lazy_fs.js that is generated for lazy loading

# Run configure if we don't have a makefile, or someone configured this
# GAP for standard building (emscripten builds will use 'emcc')
if [[ "${target_platform}" == "emscripten-wasm64" ]]; then
    GAP_ABI=64
else
    GAP_ABI=32
fi

if [[ ! -f GNUmakefile ]] || ! grep '/emcc' GNUmakefile > /dev/null; then
    emconfigure ./configure --prefix="${PREFIX}" --host="${HOST}" ABI=${GAP_ABI} \
    --with-gmp=${PREFIX} \
    --with-zlib=${PREFIX} \
    LDFLAGS="${GC_LDFLAGS} -O2"
fi;

# GAP unconditionally compiles/links with -pthread (only HPC-GAP uses threads).
# On emscripten this adds the atomics feature / shared memory, so drop it,
# except in the threads flavor, where everything is built with -pthread.
if [[ -z "${EM_FORGE_THREADS:-}" ]]; then
    sed -i.bak 's/^PTHREAD_CFLAGS = .*/PTHREAD_CFLAGS =/' GNUmakefile
    sed -i.bak 's/^PTHREAD_LIBS = .*/PTHREAD_LIBS =/' GNUmakefile
    rm -f GNUmakefile.bak
fi

# Target the Linux/Unix block to redefine shared lib extensions to static
sed -i.bak 's/SHLIB_EXT=\.so/SHLIB_EXT=.a/' Makefile.rules
sed -i.bak 's/LIBGAP_FULL = libgap$(SHLIB_EXT)\.$(SHLIB_MAJOR)/LIBGAP_FULL = libgap.a/' Makefile.rules

# Swap the dynamic linker command for the static archiver
sed -i.bak 's/.*$(QUIET_LINK)$(LINK) -o $@ $(LINK_SHLIB_FLAGS).*/\t$(QUIET_LINK)$(AR) rcs $@ $(OBJS)/' Makefile.rules

# Prevent a circular dependency from deleting the archive
sed -i.bak 's/libgap$(SHLIB_EXT): $(LIBGAP_FULL)/libgap_avoid_circular: $(LIBGAP_FULL)/' Makefile.rules

# Remove symlink creation from the install step
sed -i.bak '/ln -sf $(LIBGAP_FULL) $(DESTDIR)$(libdir)\/libgap$(SHLIB_EXT)/d' Makefile.rules
sed -i.bak '/$(INSTALL_NAME_TOOL) -id/d' Makefile.rules
rm -f Makefile.rules.bak

# Get full required packages
emmake make bootstrap-pkg-full

# Copy in files from native_build
cp native-build/build/c_*.c native-build/build/ffdata.* src/

# The EXEEXT is usually for windows, but here it lets us set GAP's extension,
# so emcc emits gap.js + gap.wasm (the html page comes from gap-web-assets;
# emitting gap.html would run emcc's html minifier, which is broken in emsdk 6x).
LINK_FLAGS="-lidbfs.js -lworkerfs.js ${GC_LDFLAGS} -sTOTAL_STACK=32mb -sINITIAL_MEMORY=2048mb -O2"

# The GC test: objects held only in C locals of the kernel must survive
# forced collections (gc_test.g). Run with a gap.js linked for node (it reads
# GAP's library from the source tree), then linked again for the package.
# -s 512m: without it GAP on wasm64 asks for more memory at the start than
# there is and aborts (OOM); whoever starts gap.js on wasm64 needs it too.
emmake make -j${CPU_COUNT} LDFLAGS="${LINK_FLAGS} -sNODERAWFS=1" EXEEXT=".js"
node gap.js -l "${SRC_DIR}" -A -q -s 512m "${RECIPE_DIR}/gc_test.g" < /dev/null | tee gc_test.log
grep -q "GCTEST PASSED" gc_test.log
rm -f gap.js gap.wasm gc_test.log

emmake make -j${CPU_COUNT} LDFLAGS="${LINK_FLAGS}" EXEEXT=".js"
emmake make install-bin install-gaproot install-sysinfo install-headers install-libgap

mkdir -p "${PREFIX}/bin/gapwasm"

cp gap.js "$PREFIX/bin/gapwasm/"
cp gap.wasm "$PREFIX/bin/gapwasm/"

EMSCRIPTEN_DIR="$(dirname "$(readlink -f "$(command -v emcc)")")"
python3 "${EMSCRIPTEN_DIR}/tools/file_packager.py" \
  "${PREFIX}/bin/gapwasm/gap.data" \
  --preload "${SRC_DIR}/pkg@/pkg" \
  --preload "${SRC_DIR}/lib@/lib" \
  --preload "${SRC_DIR}/grp@/grp" \
  --preload "${SRC_DIR}/doc@/doc" \
  --preload "${SRC_DIR}/hpcgap@/hpcgap" \
  --separate-metadata \
  --js-output="${PREFIX}/bin/gapwasm/gap.data.js"

gzip -9 "${PREFIX}/bin/gapwasm/gap.data"
cp -a "$SRC_DIR"/web/* "$PREFIX/bin/gapwasm/"

mkdir -p "${PREFIX}/share/licenses/${PKG_NAME}"
cp "${SRC_DIR}/LICENSE" "${PREFIX}/share/licenses/${PKG_NAME}/"
