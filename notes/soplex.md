# soplex

## Changes

- **soplex, scip, pyscipopt** (build 1): soplex was built without Boost, so
  without its rational solver ("rational solve without Boost not defined!",
  found by polymake's configure): it looks for Boost's cmake files, and
  `libboost-headers` ships none. Both builds get a stand-in
  (`boost-cmake/`, as arrow). scip is built with `EXACTSOLVE=ON` (it
  switched itself off). Tests for both added.
