#!/bin/bash
# R packages are installed by our own wasm R, which node runs as a program
# of this machine (r-base: lib/R/bin/R and Rnode.js). No native R is used:
# the R dependencies of a package are the wasm packages in $PREFIX.

export R="${PREFIX}/lib/R/bin/R"
# --no-multiarch: R takes bin/exec/R.wasm for a second architecture
export R_ARGS="--no-multiarch --no-byte-compile --no-test-load --library=$PREFIX/lib/R/library"
# flang cannot compile COMMON blocks for wasm: see bin/flang-weak-common.
# R reads this file after its own etc/Makeconf, which stays as installed.
export R_MAKEVARS_USER="${BUILD_PREFIX}/share/cross-r-base/Makevars"
# `R` and `Rscript` by name (configure scripts) are the wasm R too, also
# while a recipe still has a native R in its build environment
export PATH="${BUILD_PREFIX}/share/cross-r-base/bin:${PATH}"
