#!/bin/bash
set -ex 

# =========================================================================
# PHASE 1: Build Js_of_ocaml bundle
# Use a subshell to isolate the environment changes
# =========================================================================
(
  unset CC CXX CFLAGS CXXFLAGS LDFLAGS OPAMSWITCH
  export OPAMROOT=$SRC_DIR/opam_root
  cd ocaml
  opam init --disable-sandboxing --no --compiler=5.5.0
  opam install dune
  opam exec -- dune pkg lock
  # dune downloads each file from the host its author chose. Those not on
  # github.com are taken from the archive cache of opam (named by checksum,
  # the one opam itself uses): gitlab.inria.fr (menhir) answers a script with
  # an html page. The checksum in the lock file is still checked. Not those
  # on github.com: the cache does not have dune's own variants of packages
  # (ocamlbuild.0.16.1+dune).
  perl -0pi -e 's{\(url\s+https://(?!github\.com/)\S+?\)(\s*\(checksum\s+(\w+)=((..)\w+)\))}{(url https://opam.ocaml.org/cache/$2/$4/$3)$1}g' dune.lock/*.pkg
  grep -h -A1 "(url" dune.lock/*.pkg
  opam exec -- dune build --profile release
)

# Copy the build artifacts
mkdir -p ocaml-build
cp -r ocaml/_build/default/src/* ocaml-build/

# =========================================================================
# PHASE 2: Build Xeus WASM kernel
# Here, the standard rattler-build environment variables are available again
# =========================================================================
mkdir -p build
cd build
unset LDFLAGS
cmake -S ${SRC_DIR} -GNinja ${CMAKE_ARGS}    \
    -DCMAKE_BUILD_TYPE=Release               \
    -DCMAKE_PREFIX_PATH=${PREFIX}            \
    -DCMAKE_INSTALL_PREFIX=${PREFIX}

ninja install
