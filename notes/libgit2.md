# libgit2

## Known issues

- A program linked with it needs a larger stack than emscripten's default of
  64 KiB (`-sSTACK_SIZE=1MB`): a clone overflows it (buffers of 4 KiB for
  paths), which shows as "table index is out of bounds".
- `git stash` loses a change that keeps the size of the file and is made in
  the same second as the last commit: the stash has the old contents, without
  an error (1.9.8 and 2.0.0; timestamps are in whole seconds, `USE_NSEC=OFF`).

## Changes

- **libgit2** (`libgit2-static`) 2.0.0: NTLM authentication is off as in the
  old repo (it is only for HTTP, which git2cpp does itself), `REGEX_BACKEND`
  is now called `USE_REGEX`. The test program `test_libgit2.c` commits to and
  clones repositories with SHA1, SHA256 and reftables. No limit for version
  updates any more: a new major version is published, but used only when the
  pin moves. What 2.0 changes for the packages that use it: callbacks for the
  checkout progress return an `int`, a `git_oid` of only zeros is invalid,
  `git_oid` is larger.
- **libgit2** (`libgit2-static`): installs its license into
  `share/licenses/libgit2-static`, so that packages linked with it can ship it.
  `zlib-static` may be any 1.x and `pcre2-static` any 10.x at runtime, as
  their pins.
