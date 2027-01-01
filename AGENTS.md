# emscripten-forge recipes (v2)

Recipes for conda packages targeting `emscripten-wasm32` and `emscripten-wasm64`,
built with rattler-build. The tooling (`emforge`) lives in
`emscripten-forge-tooling-v2`. There is no migration state anywhere: a
migration is a change to `pins.yaml` or `variant.yaml`, and what is left to build is the
difference between the rendered recipes and the channel.

Status: early rewrite. If something below says "planned", it does not exist yet.

## Facts

- Channel: `https://prefix.dev/emscripten-forge/7x-experimental` (may be renamed;
  it is one config value, do not hardcode it anywhere else).
- Uploads happen from `.github/workflows/publish-packages.yaml`, via
  prefix.dev trusted publishing (no API key). The one exception: osx-arm64
  packages built on a Mac when GitHub has no Mac runner
  (`docs/development/ci.md`).
- Python 3.14 and 3.15, R 4.5 and 4.6, emscripten 7.0.5; compiled code is
  built with and without threads (`variant.yaml`).

## Commands

Run from the repo root; `pixi run emforge --help` is the reference.

- `pixi run emforge list`: every package the recipes produce.
- `pixi run emforge build <name> --dry-run`: show the build commands; without
  `--dry-run` it builds into `output/`.
- `pixi run emforge lint`: check the repo rules; run it before every commit.
- `pixi run emforge dependents <name>`: what to rebuild after `<name>` changed.
- `pixi run emforge port status`: ported recipes that changed in the old repo,
  and old recipes not ported yet. Needs a checkout of the old
  `emscripten-forge/recipes` repo at `../recipes` with the `upstream` remote fetched.
- `pixi run emforge bump <name>`: update a recipe to the newest upstream
  release. `bump-recipes.yaml` opens a pull request for each such update (a few
  per day); close one to decline that version, or limit the recipe with
  `extra: version-updates`. Dependents and pins in `pins.yaml` are not
  updated: a version newer than its pin is published, but used only when the
  pin moves (a migration).
- `pixi run emforge pin`: write the pin of every package that has none (every
  wasm package needs one, `emforge lint`); `emforge pin <name>` moves a pin to
  the newest version.
- `pixi run emforge migrate`: the recipes with packages the channel does not
  have, and the pins that are behind. `migrate.yaml` opens the pull requests.
- `pixi run emforge rerun test-recipes.yaml publish-packages.yaml --dry-run`:
  the runs `rerun.yaml` would start again (jobs GitHub dropped because it had
  no Mac runner).
- Maintainers only (the line counts from people with write access): a pull
  request that needs another one first says so in a line of its
  description or a comment: `@emscripten-forge-bot wait for #85` (until it
  is merged) or `@emscripten-forge-bot wait for publish of #85` (and its
  packages are on the channel). It builds nothing until then; `rerun.yaml`
  starts its checks (`emforge wake`). See `docs/development/ci.md`.
- `pixi run emforge licenses`: the licenses of the static and header-only
  libraries inside each package, and the ones to look at (copyleft).
- `pixi run emforge automerge --dry-run`: which of the pull requests with the
  label `automerge` `automerge.yaml` would merge (after a green test run and every 2 hours, only if all
  checks are green), and why the others wait. The bot labels its own; label
  yours when it is ready. Rules: `docs/development/ci.md`.
- `pixi run emforge port add <old folder> --to <new folder>` and
  `pixi run emforge port update --all`: copy a recipe, merge later old-repo fixes.

## Layout

- `emforge.toml`: channels, upload channel, recipe folders and their platforms,
  the lists `static`, `header_only` and `noarch_allowed`, the bot account, and
  where the old repo is. `emforge.port-ci.toml`: a short copy for the status
  page of the website.
- `ported/<folder in the old repo>.json`: one file per ported recipe, written
  by `emforge port`; never edit by hand.
- `migrations/<package>.yaml`: only while a migration runs (see
  `docs/development/ci.md`); "Migrate" deletes the file when it is done.
- `notes/<recipe folder name>.md`: what is special about a recipe, one file per
  recipe so that pull requests do not conflict. Sections, each only if needed:
  "Known issues" (does not work, or only within limits), "Upstream" (`- [ ]`:
  to be fixed there; ticked when merged), "Changes" (where the recipe differs
  from the old repo's and why; not version bumps). What concerns several
  recipes goes to the main one, the rest to `notes/general.md`. Not inside the
  recipe folder: that is copied into the package, and a change there starts a build.
- `KNOWN_ISSUES.md`: only limits that are not of one recipe (threads, CI, browsers).
- `recipes/recipes_native/`: packages that run on the build machine (compilers, cross tools, testers).
- `recipes/recipes_wasm/`: packages for the wasm platforms.
- Recipes can be nested at any depth, e.g. `recipes_native/emscripten/emscripten-mt/recipe.yaml`.
  A recipe is a folder with a `recipe.yaml`; its identity is the package name in
  the rendered recipe, not the folder name.
- `variant.yaml`: build variants, for all recipes (python and R versions, compilers, the threaded flavor).
- `pins.yaml`: the pin of every wasm package. Only wasm recipes are built with
  it; a native recipe that needs `zlib` or `sed` does not get ours.
- `docs/`: the website (the content of emscripten-forge.org: how-tos, blog,
  project pages), copied from the old repo and adapted to 7x. Sphinx with
  Markdown pages; `pixi run -e docs docs` builds it into `docs/_build`,
  `pixi run -e docs docs-watch` serves it and rebuilds on changes. Blog posts
  are kept as they were written. `build-website.yaml` builds it and publishes
  it to the GitHub Pages of this repo, as a preview; emscripten-forge.org is
  still built from the old repo. The page `development/status` is written by
  `docs/conf.py` and is not in git.

## Fixing a failed build

Do not start a long build from scratch for every try. A new `emforge build`
makes new environments, unpacks the sources again and compiles everything.

- A failed (or stopped) local build keeps its folder:
  `output/bld/rattler-build_<name>_<number>/` with `work/` (the sources as
  patched, the build tree), `build_env/` and the host environment.
- Continue there: `cd` into `work/`, `source build_env.sh`, then run the
  command that failed (`ninja`, `make`, one compiler call), or
  `bash conda_build.sh` for the whole script. Only what changed is compiled
  again.
- Fix the source in `work/` until it builds and its test passes, then carry
  the fix into the recipe (a patch, `build.sh`, `recipe.yaml`).
- Finish with one clean `emforge build` of the final recipe. A build continued
  by hand shows that the fix works, not that the recipe does (a patch may not
  apply to fresh sources). Only packages of a clean build are uploaded.
- For a recipe that builds in a few minutes a restart is fine.
- CI cannot continue a build: every push builds from scratch. So find the
  errors of a long build locally (one variant), or make one CI run show as
  many as it can (`ninja -k 0`), and download the packages and logs of a
  pull request check (`gh run download <run id>`) instead of building again.

## Tests with threads

`pytester` starts the threads flavor as a kernel in the browser does: a pool
of 4 threads that never grows, 2 reported cores. A thread asked for when the
pool is empty raises `RuntimeError: can't start new thread`. Details and the
user's side: `docs/development/threads.md`. Example:
`recipes/recipes_wasm/numexpr/test_numexpr.py`.

- Tests with and without threads are in the same file. Markers:
  `@pytest.mark.threads` (only in the threads flavor),
  `@pytest.mark.no_threads` (only without), `@pytest.mark.in_thread` (the
  test runs in a new Python thread that is joined afterwards; threads flavor
  only).
- Fixture `thread_pool`: `size`, `cores`, and `free()`, the number of threads
  that can still be started.
- Every package with compiled code should have one `in_thread` test that
  imports it and computes something: a kernel may run user code in a thread.
  A test of the first import is the first test of the file, and the file does
  not import the library at its top.
- A package that starts threads of its own also tests that:
  - the threaded path really ran (a large enough input; a small one is often
    computed without threads), and
  - how many threads it keeps afterwards, compared with `==`:
    `assert thread_pool.free() == thread_pool.size - thread_pool.cores`.
    A library that did not start its threads must fail too.
  - asking for more threads than are free gives an error or fewer threads,
    not an abort.
- Its default number of threads is the number of cores the runtime reports.
  No number of threads in a patch, no thread environment variables.
- A package has to work with the pool of 4. `pytester --pool 4 8/4` adds a
  run with a pool of 8 and 4 cores; never raise the first number to make a
  test pass. Fix the package or the test. An exception (numpy's own test
  suite starts 16 threads) needs a comment with the reason.
- "Tested" means the flavor was exercised: before a threads build counts as
  tested, its test must have run the threaded code.

## Rules

- Emscripten ABI: packages with compiled code are pinned through the
  `emscripten-abi` package. Its version is `emscripten_abi` in `variant.yaml`:
  the emscripten release that introduced that ABI; it only changes on a real
  break. Only compiler packages (`emscripten_emscripten-wasm32/64`) run-export
  it. Run exports are not transitive, so do not add the export to cross-python,
  python or `emscripten-core`, and never pin it by hand in a recipe.
- ABI flavor: the build string of `emscripten-abi` names the flavor,
  `nothreads` or `pthreads`. The compilers export
  `emscripten-abi ==<abi> nothreads_*`, so flavors can never be mixed in one
  environment. The threaded flavor is the flags package
  `emscripten-mt_emscripten-wasm32/64` (depends on the compiler, adds
  `-pthread`, sets `EM_FORGE_THREADS=1`, exports `pthreads_*`). It is listed
  under `c_compiler` in `variant.yaml`, so every recipe that uses the compiler
  is built once per flavor. A build script that must differ reads
  `EM_FORGE_THREADS`. A recipe opts out with `build: skip: c_compiler == "emscripten-mt"`;
  a header-only recipe that uses the compiler also ignores the `emscripten-abi`
  run export, so its one build fits both flavors.
- While the channel is in development (`7x-experimental`): when a build on the
  channel is replaced by a newer one, delete the old file. Run the workflow
  `publish-packages.yaml` by hand with the `delete` input
  (`<platform folder>/<file name>`, space separated); it calls `emforge delete`.
  This ends when the channel is used for real: the delete job and the delete
  right of the trusted publisher are removed then.
- Shared libraries are always unversioned: `lib/libfoo.so`, a real file. No
  `libfoo.so.1.2.3`, no symlinks between them. The compiler package tells cmake
  so; `generic-testing` fails a package that ships a versioned or symlinked
  `.so`.
- No threads is the default flavor for consumers: the `pthreads` build of
  `emscripten-abi` is down-prioritized (`track_features`), so the solver only
  picks threaded packages when asked, e.g. `emscripten-abi=*=pthreads_*`.
  When a newer `pthreads` build is uploaded, delete the older ones: a build
  without the feature would win.
- Flags that are wrong for an ABI flavor are removed by the compiler, not by
  each recipe: `emcc` drops the command line flags listed in
  `EM_FORGE_REMOVE_FLAGS` and prints what it dropped (`emscripten-core` patch
  `0008`). The list is set by the compiler packages' activation scripts
  (`-pthread` in the no-threads flavor). To remove another flag everywhere,
  add it there; do not `sed` it out of one recipe's Makefile.
  Flags that must never be used with a compiler package stop the build:
  `EM_FORGE_FORBIDDEN_FLAGS` (`-m64` with the wasm32 compiler). `emcc` knows
  the compiler package from `EM_FORGE_COMPILER`.
- Prefer the "system" library (our own package) over a copy bundled in the
  source of another package: add a recipe for the library and build against
  it. Keep a bundled copy only when the library is not usable on its own
  (e.g. HACL* in CPython) and say so in a comment.
- When a ported recipe is wrong or problematic, fix it; do not carry the
  problem over. Record every such change in `notes/<recipe>.md` in the same
  commit.
- A ported recipe keeps its changes from the old repo flowing in through
  `emforge port update`; do not re-copy files by hand.
- Every recipe in `recipes/recipes_native/` must build for both linux-64 and
  osx-arm64 (or be `noarch`). No platform skips: wasm recipes must be buildable on either machine.
- A package that only works on wasm is not `noarch`, even if it is pure Python.
  Build it per wasm platform. `noarch` is only for packages usable on any platform.
- Do all work through `pixi run emforge ...`. Do not call
  `rattler-build` directly in CI.
- `extra: test-with: [maturin-test]` in a recipe: packages of other recipes
  that the check of a pull request also builds and tests when this recipe
  changes (a test: not uploaded, its package sizes are not reported). Every
  native recipe must have it (`emforge lint` checks that); add it to others where the
  recipe's own tests cannot show that it works for the packages that use it.
  List one or two small packages, not a heavy one such as pytorch. See
  `docs/development/ci.md`.
- Do not edit build numbers by hand for rebuilds; migrations do that: change the
  pin in `pins.yaml` (`emforge pin <name>`) and add
  `migrations/<name>.yaml`, the workflow "Migrate" opens the pull requests (see
  `docs/development/ci.md`). When a newer version than a pin is on the
  channel, "Migrate" opens that pull request too (branch `pin/...`).
- A package with a static library is named `*-static` and is on the list
  `static` in `emforge.toml` (header-only: `header_only`); it installs its
  license into `share/licenses/<name>/`, and what is built with it has
  `${{ PREFIX }}/share/licenses/*/*` in `license_file` (see
  `docs/development/variant_config.md`).
- Update this file in the same commit as the change it describes.

## Skills

In `.claude/skills/<name>/SKILL.md`; each is the order of work for one task
and points to the docs for the details. An agent that does not load skills
reads the file when it starts such a task.

- `author-recipe`: add a package, or take one over from the old repo.
- `fix-build`: find the cause of a failed build or test and fix the recipe.
- `review-bump`: judge a version-update pull request of the bot.

Planned: `run-migration`.
