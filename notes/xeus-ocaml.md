# xeus-ocaml

## Upstream

- [ ] **xeus-ocaml**: the OCaml dependencies are not pinned. Its recipe runs
  `dune pkg lock` in the build (no `dune.lock` in the repository), so the
  versions are those of the day, and dune downloads each archive from the
  host of its author with no mirror (`gitlab.inria.fr` for menhir no longer
  serves scripts, 2026-12-26). Our `build.sh` takes those archives from the
  opam cache.

## Changes

- **xeus-ocaml** build 2 (not on the channel before, so the number stays):
  the build failed with "Invalid checksum" for `menhirSdk.20260209`. dune
  (`dune pkg lock`, then `dune build`) downloads the archive of every OCaml
  dependency from the host its author chose, and since 2026-12-26
  `gitlab.inria.fr` answers a script with an html page ("Serveur occupé /
  Busy server", status 200) instead of the menhir archive; its sha512 is the
  one in the error. The archive itself and its checksum in opam-repository
  did not change. `build.sh` now rewrites the lock file after `dune pkg
  lock`: a file that is not on `github.com` is taken from the archive cache of
  opam (`https://opam.ocaml.org/cache/<kind>/<first two>/<checksum>`, the
  place opam itself downloads from, already used by `opam init` in this
  build). dune still checks the checksum. Files on `github.com` keep their
  url: the packages of dune's overlay repository (`ocamlbuild.0.16.1+dune`)
  are not in the cache. `raw.githubusercontent.com` goes to the cache too: it
  answered 503 once in the first run of the fix. The versions are still chosen at build time (`dune pkg
  lock` with the opam-repository of that moment): not changed here.
- **xeus-ocaml**: ships the licenses of the static and header-only libraries
  it is built with (`license_file`).
