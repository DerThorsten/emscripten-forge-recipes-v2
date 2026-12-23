# Handover (written 2026-12-16)

Read this whole file before you do anything. Then read `AGENTS.md` and
`PORTING_CHANGES.md` in this repo. Delete this file when its "Next steps" are
done.

## What this project is

A rewrite of emscripten-forge (conda packages for WebAssembly). Three repos,
all on this machine, all owned by GitHub user `DerThorsten`:

| Repo | Path | What |
|---|---|---|
| tooling | `/Users/thorstenbeier/src/emscripten-forge-tooling-v2` | the `emforge` command line tool |
| recipes | `/Users/thorstenbeier/src/emscripten-forge-recipes-v2` | recipes, `variant.yaml`, CI (this repo) |
| migrations | `/Users/thorstenbeier/src/emscripten-forge-migrations-v2` | docs only so far |

The old repo is `/Users/thorstenbeier/src/recipes`. **Never change it.** You
only read it and copy recipes out of it with `emforge port add`.

## Rules you must follow (the user insists on these)

Shell commands:

1. One plain command per Bash call. No `&&`, no `;`, no `$(...)`, no `for`
   loops, no shell variables, no `cd`.
2. Always literal absolute paths.
3. Change files only with the Edit / Write tools. Never `sed -i`, never
   `echo > file`.
4. Temporary files go into the session scratchpad, not into a repo.

Work style:

5. Keep it simple. Less code is better. No new documents unless asked.
6. If a recipe is wrong or problematic: fix it, do not ask. Write one entry
   per fix into `PORTING_CHANGES.md` in the same commit.
7. Design changes (renaming or splitting packages, new mechanisms) you ask
   the user first.
8. Shared libraries are always unversioned (`libfoo.so`, a real file).
9. Prefer our own package of a library over a copy bundled in another
   package's source ("system" over "bundled").
10. Do not remove a wrong compiler flag in one recipe with `sed`. Add it to
    the compiler's list instead (see "Flag filter" below).
11. Local commits are allowed without asking. No `Co-Authored-By: Claude`
    line or any other Claude attribution in commits or pull requests.
12. Use `git add -A` before `git commit` (new files are missed otherwise).
13. Pushing the tooling repo is routine. **Pushing the recipes repo starts CI
    that uploads packages: ask the user before you push it.**
14. Never say something works unless you ran it and saw it pass. Say plainly
    what is not tested.

## How to run things

Build packages (always this form; `NAMES` are package names, not folders):

```
pixi run --manifest-path /Users/thorstenbeier/src/emscripten-forge-recipes-v2/pixi.toml emforge build NAMES --platform emscripten-wasm32 --config /Users/thorstenbeier/src/emscripten-forge-recipes-v2/emforge.toml
```

- `--platform emscripten-wasm32` for packages under `recipes/recipes_wasm`.
- `--platform native` for packages under `recipes/recipes_native`.
- A Python build takes about 50 minutes: run it in the background.
- Run only **one** build at a time. All builds write to
  `/Users/thorstenbeier/src/emscripten-forge-recipes-v2/output`.
- To see the result of a build log, grep it for
  `Archive written|all tests passed|Error:|error:`. Do not read whole logs.

Copy a recipe from the old repo:

```
pixi run --manifest-path /Users/thorstenbeier/src/emscripten-forge-recipes-v2/pixi.toml emforge port add recipes/recipes_wasm/NAME --config /Users/thorstenbeier/src/emscripten-forge-recipes-v2/emforge.toml
```

Tooling tests (must stay green, 17 tests now):

```
pixi run --manifest-path /Users/thorstenbeier/src/emscripten-forge-tooling-v2/pixi.toml test
```

### A trap you will hit: "hash mismatch when extracting"

If you rebuild a package and its file name does not change, rattler-build
keeps the old checksum in its local index and the next test fails with
`hash mismatch when extracting ...`. This is **not** a recipe bug.
Fix: delete the old `.conda` files of that package from
`output/emscripten-wasm32` (or `output/osx-arm64`, `output/noarch`) **before**
you rebuild, then build again. If it still happens, delete the four
`output/*/repodata.json` files (rattler-build writes them again). It cannot
happen in CI.

## State right now

**Update 2026-12-17** (newer than the rest of this section): steps 1 to 5
are done. The threaded flavor is on (`emscripten-mt` in `variant.yaml`).
Built and tested on macOS arm64 for wasm32, in both flavors and for Python
3.14 and 3.15: all libraries, Python, pyjs 7.0.0, pytest, numpy 2.5.5
(numpy's own test suite passes in the browser). The tooling has
`emforge verify` (checks built packages; the publish workflow runs it before
the upload). `PORTING_CHANGES.md` lists what is known and not fixed.
Continue with step 6.

### Tooling repo

Clean, pushed, at commit `10b8524` ("build: order recipes, not packages").

### Recipes repo

- Pushed: up to `f0a9283`.
- Local commits, not pushed: `9f5ae11`, `35dd060`, `4f333c6`, and the commit
  "Python 3.15, system mpdecimal and expat, flag filter in emcc, cleanups".
- `pixi.toml` pins the tooling at `10b8524978d067c13348a0a3735ffaf4c32fc571`.
- Steps 1 to 3 below are done; continue with step 4.

### What is verified (built and tested on macOS arm64, for wasm32)

- Compiler packages, final state: `emscripten-core` build 2,
  `emscripten_emscripten-wasm32` and `-wasm64` build 3,
  `emscripten-mt_emscripten-wasm32` and `-wasm64` build 3,
  `emscripten-abi` flavors `nothreads_2` and `pthreads_2` (`pthreads` is
  down-prioritized: a solve without a flavor request picks `nothreads`,
  checked with `pixi exec --list`).
- Libraries: `zlib` (4 packages), `liblzma-static`, `libopenssl-static`,
  `libsqlite-static`, `libbzip2-static`, `libffi-static`, `libuuid-static`,
  `zstd-static`, `mpdecimal-static`, the 4 expat packages,
  `generic-testing` 0.4.0, `cross-python`.
- Python 3.14.3 and 3.15.3: all 16 packages (8 per version) built and passed.
  The tests run 22 Python tests with the core alone (node) and with all
  extension modules (node and chromium).

### What is NOT verified

- Anything for `emscripten-wasm64`.
- Anything on Linux.
- The threaded flavor of every library (it is switched off, see below).
- `emforge delete` against the real channel.
- The new CI workflow layout.

## Next steps, in this order

### Step 1 (done): get the full Python build green

Goal: `emforge build python --platform emscripten-wasm32` ends with exit code 0.
That means 16 packages (8 per Python version), each with `all tests passed`.

1. Check the log above. If it passed, go to step 2.
2. If it failed with "hash mismatch": use the trap fix above, rebuild.
3. If it failed for another reason: read about 60 lines before the first
   error, fix the recipe, add a line to `PORTING_CHANGES.md`, delete the old
   python `.conda` files from `output/emscripten-wasm32`, rebuild.
4. Expect failures in Python 3.15 tests. The recipe is
   `recipes/recipes_wasm/python`. One folder builds both versions; a
   difference between the versions is written as `if: ver2 == "3.14"` in
   `recipe.yaml` or as a check in `build.sh`. Do **not** make a second folder.

### Step 2 (done): move the tooling pin

In `/Users/thorstenbeier/src/emscripten-forge-recipes-v2/pixi.toml` change the
`rev` of `emforge` to `10b85249...` (get the full hash with
`git -C /Users/thorstenbeier/src/emscripten-forge-tooling-v2 rev-parse HEAD`
and type it in by hand). Then run:

```
pixi install --manifest-path /Users/thorstenbeier/src/emscripten-forge-recipes-v2/pixi.toml
```

Do this only while no build is running.

### Step 3 (done): commit the recipes repo

`git add -A`, then one commit. Suggested message:
"Python 3.15, system mpdecimal and expat, flag filter in emcc, cleanups".
Do **not** push yet.

### Step 4 (done 2026-12-16): push and clean the channel

Pushed `c702a73`; publish run `49916553068` started by the push (check its
result with `gh run view 49916553068 --repo DerThorsten/emscripten-forge-recipes-v2`).
The four files below were deleted by run `49916800449` ("deleted 4
package(s)"); `pixi search` no longer finds them. What follows is kept for
reference.

Ask the user before pushing the recipes repo. After the push, the workflow
`publish-packages.yaml` uploads to `emscripten-forge/7x-experimental`.
Then these three old files must be deleted from the channel with the
workflow's `delete` input (ask the user first, deleting cannot be undone):

```
noarch/emscripten-abi-7.0.5-h0cad285_0.conda
linux-64/emscripten_emscripten-wasm32-7.0.5-h6251004_0.conda
linux-64/emscripten_emscripten-wasm64-7.0.5-h6251004_0.conda
linux-64/emscripten-core-7.0.5-hb0f4dca_0.conda
```

Delete them only after the new builds (core 2, compilers 3, abi `_2`) are
on the channel. The old `emscripten-abi` build has no flavor in its build
string; while it is there, a solve may pick it.

### Step 6: what is open after step 5

1. Threads inside pyjs work (done 2026-12-17, see `PORTING_CHANGES.md`).
   Open: send the two `pyjs_code_runner` patches upstream; put pyjs patch
   `0002` on the pyjs branch `threads2` (checkout
   `/Users/thorstenbeier/src/pyjs`, the change is there, uncommitted). Keep
   pyjs changes small and as patches in `recipes/recipes_wasm/pyjs/patches`:
   they cannot go to pyjs `main`.
2. openblas for numpy: needs the flang compiler and `libflang-rt-static`
   from the old repo. Then add `openblas-dev` to numpy's host requirements
   (no-threads flavor only) and switch numpy patch `0002` back on for it.
3. `emscripten-wasm64`: Python and everything after it is not verified.
4. Check each publish run on GitHub; a failure there is usually Linux- or
   wasm64-only.

### Step 5 (done 2026-12-17): threaded Python

1. The old repo has the work on branch `threads` (commits `1edd97e01`,
   `1c63b9c1f`). Use it with `emforge port update --ref origin/threads`.
   What it contains: emscripten-core patch
   `0007-dylink-pad-table-when-syncing-a-library-in-a-thread.patch`, Python
   configured with `--enable-wasm-pthreads`, tests that run Python on its own
   pthread with `-sPTHREAD_POOL_SIZE=4`.
2. Then switch the threaded flavor on: in `variant.yaml` uncomment the two
   `# - emscripten-mt` lines.
3. Every recipe that uses `${{ compiler('c') }}` is then built twice.
   Recipes read `EM_FORGE_THREADS` (`1` in the threaded flavor, unset
   otherwise). `zstd`, `sqlite`, `openssl3`, `liblzma` already do.

### Later (do not start without the user)

Migration commands in `emforge`, more lint rules, wasm64 builds, version-bump
bot, review bot.

## Things you need to understand

### ABI flavor

- Package `emscripten-abi`: version = emscripten ABI (7.0.5), build string =
  flavor (`nothreads_0` or `pthreads_0`).
- Only compiler packages export it. `emscripten_emscripten-wasm32/64` export
  `nothreads`; `emscripten-mt_emscripten-wasm32/64` export `pthreads`.
- `emscripten-mt` is not a second compiler. It depends on the normal compiler
  and its activation script adds `-pthread` and sets `EM_FORGE_THREADS=1`.
- `generic-testing` (run in every wasm recipe's test) fails a package whose
  content does not match its flavor.

### Flag filter (new today)

`emscripten-core` patch `0008` changes `emcc.py`. It reads three variables
that the compiler packages set in their `activate.sh`:

- `EM_FORGE_REMOVE_FLAGS`: flags that are dropped and reported.
- `EM_FORGE_FORBIDDEN_FLAGS`: flags that stop the build with an error.
- `EM_FORGE_COMPILER`: name of the compiler package, used in messages.

To change what is removed or refused: edit the `activate.sh` of
`emscripten_emscripten-wasm32`, `emscripten_emscripten-wasm64` or
`emscripten-mt`, bump that recipe's build number, rebuild it with
`--platform native`. To change the mechanism: edit the patch (keep the hunk
header line counts right, test with `patch -p1 --dry-run`), bump
`emscripten-core`, rebuild all five compiler packages.

Limits: flags inside response files (`@file`) and flags from `EMCC_CFLAGS`
are not looked at.

### Python packages

- `python` = the standard library, without extension modules for ssl,
  sqlite3, lzma, CJK codecs, test modules.
- Those are separate packages: `python-ssl`, `python-sqlite3`, `python-lzma`,
  `python-cjkcodecs`, `python-test-modules`. A recipe that needs one lists it.
- `libpython-static` = `libpythonX.Y.a` and headers.
- `python-dev` = `python` + `libpython-static` + pkg-config files.
- `libpython` = `lib/libpythonX.Y.so`, the whole interpreter as one side
  module, for a main module without Python that loads it with `dlopen`
  (`r-reticulate` in the normal R). It brings `python`.
- Versions come from `python:` in `variant.yaml` (3.14 and 3.15).
- libmpdec and expat are our packages `mpdecimal-static`, `libexpat-static`.

## Open questions for the user (do not decide these yourself)

- Exact or loose `emscripten-abi` pin across emscripten versions.
- When to take rattler-build pull request 3027 out of draft.
- Should any native change start the macOS CI job (simpler rule)?
- `cross-python` has version 3.14.3 but serves every Python version: rename
  the version?
- `pin_subpackage` resolves to the wrong Python version in outputs whose
  variant does not contain the exact python build (worked around with
  `same_build` in the python recipe); looks like a rattler-build bug.
- The "hash mismatch" trap looks like a rattler-build bug; the user has a
  checkout at `/Users/thorstenbeier/src/rattler-build` and may want a fix.
