# gdcm

## Changes

- **gdcm**: two staging builds instead of one. `gdcm-cpp` (C++ only, no
  python or swig, `GDCM_WRAP_PYTHON=OFF`) gives `gdcm-static`; `gdcm-python`
  (the same sources with the python module) gives `python-gdcm`. With one
  staging that had python in host, `gdcm-static` was built once per Python
  (py314/py315 in its build string) with the same content, which
  `emforge verify` refuses. `python` added to host (the port fix).
- **gdcm** (build 1): zlib, expat, openjpeg and uuid are our packages
  (`GDCM_USE_SYSTEM_*=ON`; `pkg-config` in build, gdcm finds openjpeg with it
  only), not gdcm's bundled copies: `libgdcmzlib.a` defined the same symbols
  as `libz.a` (`deflate`, ...), which is a problem for whoever links both
  (opencv). `gdcm-static` no longer has `libgdcmzlib.a`, `libgdcmexpat.a`,
  `libgdcmopenjp2.a`, `libgdcmuuid.a` and depends on the four static
  packages. charls, the 8/12/16 bit libjpeg and socket++ stay bundled (no
  package of ours; their symbols clash with nothing in opencv's host env).
- **gdcm** (build 2): `gdcm-static` installs its license into
  `share/licenses/gdcm-static`, so that packages linked with it can ship it.
  `python-gdcm` ships the licenses of the static libraries it is linked with
  (`license_file`); these are only in the host environment of the staging
  build, so `build.sh` keeps their licenses for it.
