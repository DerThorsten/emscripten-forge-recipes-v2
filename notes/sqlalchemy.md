# sqlalchemy

## Changes

- **sqlalchemy**: build 1 has the Cython extensions
  (`sqlalchemy.cyextension`). Build 0 was pure Python in every variant,
  although built per flavor with the compiler: without `cython` in the
  build environment sqlalchemy leaves them out without an error.
  `REQUIRE_SQLALCHEMY_CEXT=1` makes that an error now; the test asserts
  `sqlalchemy.util.has_compiled_ext()` and uses sqlite databases in memory
  (`python-sqlite3` in the test environment; was: import only).
  2.1.10: the extensions are modules such as `sqlalchemy.engine._row_cy`,
  with a Python file of the same name as fallback, so the test looks at the
  file that was loaded, not at the module name.
