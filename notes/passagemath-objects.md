# passagemath-objects

## Known issues

- **passagemath on Python 3.15:** on the channel (28 recipes).
  passagemath-qepcad and passagemath-symbolics exist for 3.14 only (not
  looked at). The version is 10.8.16; 10.8.17 is not taken yet.

## Changes

- **passagemath-*** (the 28 compiled packages besides objects, categories
  and modules): no skip for Python 3.15 any more; pip installs with
  `--ignore-requires-python` (the release says `<3.15`). None of them uses
  the C API that 3.15 removed; the patch is in passagemath-objects. Build
  numbers raised by one.
- **every compiled passagemath package but objects, categories and
  modules**
  (10.8.16): not built for Python 3.15 (`skip: match(python, ">=3.15")`).
  The release says `python <3.15` ("requires a different Python: 3.15.3 not
  in '<3.15,>=3.11'"). No release for 3.15 yet (10.8.18rc1 still says
  `<3.15`; only the 11.0 alphas say `<3.16`).
  **passagemath-objects, passagemath-categories, passagemath-modules**
  (trial): built for Python 3.15 too, with `pip install --ignore-requires-python`. objects needs
  `python-3.15.patch` (passagemath's own code, two causes): `weak_dict.pyx`,
  `coerce.pyx` and `coerce_dict.pyx` call `PyWeakref_GetObject` /
  `PyWeakref_GET_OBJECT`, which Python 3.15 no longer has ("undeclared
  function"): a new header defines them for 3.15 on top of
  `PyWeakref_GetRef`, as Python 3.14 had them (a borrowed reference,
  safe only while the GIL is held, as it always was); and `atexit.pyx` called
  `_PyInterpreterState_GET()`, which in 3.15 reads a variable python does
  not export ("undefined symbol '_Py_tss_interp'" when the module is
  loaded): now `PyInterpreterState_Get()`. categories and modules need no patch.
  The tests of objects and categories now also fill and empty a `WeakValueDictionary`, `MonoDict` and
  `TripleDict` around `gc.collect()`, use `restore_atexit`, convert Python
  integers and ask the coercion model for its maps; the test of modules computes with
  matrices, vector spaces and real and complex fields (it only imported).
  **passagemath-objects**: the test also compares two categories (it only
  imported). **passagemath-categories**: `python-sqlite3` in run
  (`sage.all__sagemath_categories` imports `sage.databases.sql_db`:
  "No module named '_sqlite3'"); the test also computes in ZZ and QQ.
  **passagemath-graphs**: `python-ssl` in run (`sage.graphs.isgci` imports
  `ssl`: "No module named '_ssl'"); the test also builds the Petersen graph.
  **passagemath-m4ri-m4rie**: `-Wl,--allow-multiple-definition`
  (`pkg-config --static` names libz three times, and a side module takes
  the whole archive each time: "duplicate symbol: deflateInit_").
  **passagemath-lcalc**: `-lpari` (liblcalc.a is built with pari, the
  extension linked only lcalc: "undefined symbol 'avma'" when it is
  loaded); the test also finds the first zero of the zeta function.
- **passagemath-objects** ships the licenses of the static libraries it is
  linked with (`license_file`).
