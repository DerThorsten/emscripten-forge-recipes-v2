#!/bin/bash
set -eux

mkdir build
cd build

# remove all the fake pythons
rm -f $PREFIX/bin/python*

export CMAKE_PREFIX_PATH=$PREFIX
export CMAKE_SYSTEM_PREFIX_PATH=$PREFIX

# What a python main module links: the static libraries python is built
# against in this channel (the same list as in xeus-python). sqlite, openssl
# and lzma are not in it: their extension modules are packages of their own.
STATIC=$PREFIX/lib/python${PY_VER}/static
PYTHON_LIBRARIES="$PREFIX/lib/libbz2.a;\
$PREFIX/lib/libz.a;\
$PREFIX/lib/libffi.a;\
$PREFIX/lib/libzstd.a;\
$PREFIX/lib/libpython${PY_VER}.a;\
$PREFIX/lib/libexpat.a;\
$PREFIX/lib/libmpdec.a;\
$STATIC/libHacl_Hash_BLAKE2.a;\
$STATIC/libHacl_Hash_MD5.a;\
$STATIC/libHacl_Hash_SHA1.a;\
$STATIC/libHacl_Hash_SHA2.a;\
$STATIC/libHacl_Hash_SHA3.a"

cmake ${CMAKE_ARGS} ..                                      \
    -GNinja                                                 \
    -DCMAKE_BUILD_TYPE=Release                              \
    -DCMAKE_PREFIX_PATH=$PREFIX                             \
    -DCMAKE_INSTALL_PREFIX=$PREFIX                          \
    -DXEUS_PYWRAP_INSTALL_XEUS_ECHO_KERNEL=OFF              \
    -DXEUS_PYWRAP_INSTALL_XEUS_SHAKESPEARELANG_KERNEL=OFF   \
    -DXEUS_PYWRAP_INSTALL_XEUS_BRAINFUCK_KERNEL=OFF         \
    -DXEUS_PYWRAP_INSTALL_XEUS_BASIC_KERNEL=OFF             \
    -DXEUS_PYWRAP_INSTALL_XEUS_PYEXEC_KERNEL=OFF            \
    -DPYTHON_LIBRARIES="$PYTHON_LIBRARIES"                  \
    -DXEUS_PYWRAP_PYTHON_SITEARCH=$PREFIX/lib/python$PY_VER/site-packages

ninja
ninja install

# remove raw-kernel
rm -rf $PREFIX/share/jupyter/kernels/xpython-raw/
