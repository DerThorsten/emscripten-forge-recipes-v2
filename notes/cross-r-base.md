# cross-r-base

## Known issues

- Needs r-base 4.6.2 build 7 / 4.5.3 build 12 or newer in `host` (the R that
  runs under node); with an older one `$R` does not start.
- Most R recipes still list native `r-*` / `bioconductor-*` packages in
  `build` (and `emforge.toml` the channel bioconda for them). They are no
  longer used and are to be removed recipe by recipe; done so far: r-openssl,
  r-robustgasp, bioconductor-biocgenerics, bioconductor-biobase, r-matrix,
  r-rcppeigen, r-xml2, r-arrow, r-igraph, r-systemfonts, r-reticulate,
  r-gert, r-shiny, r-quanteda, bioconductor-rsamtools. A recipe that has an R dependency only in
  `build`, not in `host`, fails now; the two that had one (r-shiny:
  r-digest, r-quanteda: r-usethis) did not need it (neither is in the
  package's `DESCRIPTION`).
- A recipe must not use files of a native R (`$BUILD_PREFIX/lib/R`,
  `$BUILD_PREFIX/bin/R`, `bin/Rscript`): there is none. Two did: r-igraph
  changed the native `shlib.mk` with sed so that `$(R_HOME)/bin/R` became
  the native R, and bioconductor-rsamtools had a patch that called the
  native `Rscript` from `src/Makevars`. Both are removed: `$(R_HOME)/bin/R`
  and `Rscript` are the wasm R now and can be run.
- Many recipes have `skip: r_base >= '4.6.0'`. Where the reason was a
  missing native package for R 4.6 the skip can go (done:
  bioconductor-biocgenerics, bioconductor-biobase, r-gert, r-shiny). It
  stays where a `host` dependency has no build for R 4.6 (r-quanteda:
  r-stopwords of conda-forge).
- The native recipes `r-httpuv` and `r-dtwclust` (`recipes_native`) only
  existed for the native R; they can go when no recipe lists them in `build`.
- `R_ARGS` still has `--no-byte-compile --no-test-load`, so the packages
  have the same content as before. Both work with the wasm R (tried on eight
  packages; the install takes about twice as long). With the test load a
  package that cannot be loaded would fail at build time already.

## Changes

- **cross-r-base** (build 6): no native R. R packages are installed by our
  wasm R, which node runs as a program of the build machine (`r-base`:
  `lib/R/bin/R`, see `notes/r-base.md`); this package requires `nodejs`
  instead of native `r-base`. What is left is the activation:
  `R=$PREFIX/lib/R/bin/R`, `R_ARGS` (new: `--no-multiarch`),
  `R_MAKEVARS_USER` (a file with `FC=flang-weak-common`), and a folder first
  in `PATH` with `R` and `Rscript` that start the wasm R (for configure
  scripts that call them by name; also while a recipe still has a native R
  in `build`). Gone: writing a `Makeconf` for the native R (the wasm R has
  the right one), and copying native `.so` files over the wasm ones in
  `$PREFIX` so that the native R could load the dependencies.
  Why: every R dependency had to exist as a native package too (conda-forge,
  bioconda, or our own native recipes), in the same version as ours; R code
  run at install time ran on a 64-bit machine; `Built:` in `DESCRIPTION`
  named the build machine.

- **cross-r-base** (build 5): R packages compile Fortran through
  `bin/flang-weak-common` (`FC` in the `Makeconf` the activation writes).
  flang makes a common symbol of every COMMON block without initial values,
  and LLVM cannot write those into a wasm object ("common symbols are not
  yet implemented for Wasm"): r-mvtnorm and r-mclust did not compile. The
  wrapper compiles the file to LLVM IR, turns `common` into `weak` there
  (the linker still merges the definitions of all files, and the one of a
  BLOCK DATA, which is a normal definition, wins) and compiles the IR. The
  old repo used a package `llvm-toolchain_<platform>` (another flang and
  linker) for these recipes; it has no recipe there and is not on our
  channel. The right place is flang itself (one line in
  `flang/lib/Lower/ConvertVariable.cpp`, `declareCommonBlock`: weak instead
  of common linkage for wasm), with the next rebuild of
  `flang_emscripten-wasm`; then the wrapper can go. Fortran outside of R
  (arpack, octave: not ported) still has the problem until then.
