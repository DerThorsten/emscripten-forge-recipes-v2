#!/bin/bash
set -euxo pipefail

export CVXOPT_EMSCRIPTEN=1

# On wasm64 the compiler package sets CFLAGS="-m64". A CFLAGS variable replaces
# the flags Python was built with (sysconfig), so the extensions would be
# compiled without them. emcc gets -m64 from EMCC_CFLAGS anyway.
unset CFLAGS

# A side module takes the static libraries in whole; libblas and liblapack both
# define lsame_ and xerbla_ then. Each extension only needs what it calls.
export LDFLAGS="${LDFLAGS:-} -Wl,--no-whole-archive"

# A function declared with other arguments or another result than it is defined
# with is only a warning of wasm-ld, and the call stops the program.
export LDFLAGS="${LDFLAGS} -Wl,--fatal-warnings"

# cvxopt's C sources call BLAS/LAPACK through the plain-C interface of
# f2cblaslapack.
export CVXOPT_BLAS_LIB_DIR="${PREFIX}/lib"
export CVXOPT_BLAS_LIB="f2cblas"
export CVXOPT_LAPACK_LIB="f2clapack"

export CVXOPT_BUILD_GSL=1
export CVXOPT_GSL_LIB_DIR="${PREFIX}/lib"
export CVXOPT_GSL_INC_DIR="${PREFIX}/include"

export CVXOPT_BUILD_FFTW=1
export CVXOPT_FFTW_LIB_DIR="${PREFIX}/lib"
export CVXOPT_FFTW_INC_DIR="${PREFIX}/include"

export CVXOPT_BUILD_GLPK=1
export CVXOPT_GLPK_LIB_DIR="${PREFIX}/lib"
export CVXOPT_GLPK_INC_DIR="${PREFIX}/include"

# DSDP is not available on emscripten-forge.
export CVXOPT_BUILD_DSDP=0

export CVXOPT_SUITESPARSE_LIB_DIR="${PREFIX}/lib"
export CVXOPT_SUITESPARSE_INC_DIR="${PREFIX}/include/suitesparse"

# The sdist ships no .git directory; setuptools_scm cannot determine the
# version from it.
export SETUPTOOLS_SCM_PRETEND_VERSION="${PKG_VERSION}"

${PYTHON} -m pip install . ${PIP_ARGS} --no-build-isolation
