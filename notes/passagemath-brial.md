# passagemath-brial

## Changes

- **passagemath-brial**, **passagemath-libecm** (new in the old repo): as
  passagemath-homfly and passagemath-m4ri-m4rie (`--ignore-requires-python`
  for Python 3.15, the bot's group `passagemath`). No run dependency or
  constraint on the static libraries, they are linked into the modules.
  brial also needs `-include ctime` and `-Wl,--allow-multiple-definition`
  (libz twice). It was only imported in the test; now it computes with
  Boolean polynomials and a Groebner basis. No thread code in either;
  `groebner_basis_first_finished` of brial starts processes, which do not
  exist here. The new tests showed errors in both libraries:
- Ships the licenses of the static libraries it is linked with
  (`license_file`).
