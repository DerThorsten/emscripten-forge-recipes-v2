---
name: fix-build
description: Find the cause of a failed emscripten-forge build or test (local or in a CI run) and fix the recipe. Use when a recipe does not build, a package test fails, or a pull request check or publish run is red.
---

# Fix a failed build

## 1. Get the real error

- CI: `gh run view <run id> --json jobs`, then the log of the failed job
  (`gh api repos/<owner>/<repo>/actions/jobs/<job id>/logs`). Every job also
  keeps its packages and logs as an artifact, also when it failed:
  `gh run download <run id> --name packages-emscripten-wasm32`. The log of
  one recipe is `logs/<recipe folder>-<platform>.log`.
- Local: `output/logs/<recipe folder>-<platform>.log`;
  `pixi run emforge build <name> --json` has the last lines as `log_tail`.
- Read upwards from the first error, not the last line. Note which variant
  failed: platform (wasm32, wasm64), flavor (`emscripten`, `emscripten-mt`),
  Python or R version. A failure in one variant only is the main clue.
- `not run` means a package this recipe needs failed. Fix that one.

## 2. Check whether it is known

- `docs/development/troubleshooting.md`: common errors and their fix.
- `KNOWN_ISSUES.md`: known limits per package and for threads.
- `PORTING_CHANGES.md`: search for the error text or a similar package; most
  kinds of failure were fixed once already, and the entry says how.

Typical causes:

| Sign | Usual cause |
|---|---|
| `no candidates were found` for a package of ours | it is not on the channel yet (index lags uploads by up to 40 minutes), or it is built later in the same run |
| `emscripten-abi ... pthreads_*` cannot be solved | a dependency has no threads build |
| fails on wasm64 only | pointer size assumed 4 bytes, `-m64`, a 32 bit only assembler path |
| fails in the threads flavor only | atomics or shared memory needed in a dependency built without, or the test starts more threads than the pool has |
| `can't start new thread` in a test | the package or the test takes more than the pool of 4 gives; fix the package or the test, not the pool |
| a patch does not apply | the version was updated; redo the patch against the new source |
| a download fails every time | the server is down or changed the file; use a mirror or the release archive |

## 3. Reproduce one variant locally

```bash
pixi run emforge build <name> --platform emscripten-wasm32 \
    --extra=--variant=c_compiler=emscripten-mt --extra=--variant=cxx_compiler=emscripten-mt \
    "--extra=--variant=python=3.14.* *_cp314"
```

Pick the variant that failed. If a build under the same file name was done
before, raise the build number first, or the old package is taken from the
cache.

## 4. Fix it in the kept build folder

A failed local build keeps `output/bld/rattler-build_<name>_<number>/`:

```bash
cd output/bld/rattler-build_<name>_<number>/work
source build_env.sh
ninja -C build        # or the command that failed; bash conda_build.sh for all
```

Change the source there until it builds and its test passes. Only what
changed is compiled again. Do not start a long build from scratch for every
try; for a recipe that builds in a few minutes a restart is fine.

## 5. Carry the fix into the recipe

- A change to the sources becomes a patch in `patches/`, with a line on why.
  Keep it small and of a kind upstream could take.
- Fix the cause where it is. A flag that is wrong everywhere belongs in the
  compiler package (`EM_FORGE_REMOVE_FLAGS`), not in each recipe.
- Not a fix: skipping the variant, dropping the failing test, a larger thread
  pool, a hard-coded number of threads. If a variant really cannot work, skip
  it with a comment that says why, and add a row to `KNOWN_ISSUES.md`.
- Then one clean `pixi run emforge build` of the final recipe, and
  `pixi run emforge verify`. The build continued by hand shows that the fix
  works, not that the recipe does.

## 6. Hand it to CI

- Push to a branch and open a draft pull request; CI builds all variants.
- Entry in `PORTING_CHANGES.md` for every deliberate change to a ported
  recipe, in the same commit.
- If the failed run was a publish run on `main`: after the fix is merged,
  check that the next publish run is green, and that recipes the failed run
  left as `not run` were built too.
- Report what was reproduced, what the cause was, which variant was built and
  tested locally, and what only CI has checked.
