# fplll

## Changes

- **fplll, ppl, linbox, eclib, fflas-ffpack**: a missing standard header.
  The libc++ of emscripten 7 no longer brings in `<type_traits>`,
  `<functional>` and `<exception>` through other headers, so
  `std::result_of` (fplll `thread_pool.hpp`), `std::mem_fun_ref` (ppl
  `Powerset_inlines.hh`, `Pointset_Powerset_inlines.hh`), `std::terminate`
  (linbox `matpoly-mult-fft.h`, `order-basis.h`; fflas-ffpack
  `rns-double-recint.inl`) and `std::function` (eclib `mat.cc`, through
  `templates.h`) were not declared. One patch per recipe adds the include;
  all but eclib's `mat.cc` are installed headers, so users of the packages
  had the same error. **fflas-ffpack**: build 1 (linbox includes its
  header). The same cause as boost-cpp above.
- **fplll** (build 1): installs its license into `share/licenses/fplll-static`,
  so that packages linked with it can ship it.
