---
name: author-recipe
description: Add a new package to emscripten-forge 7x (a recipe under recipes/recipes_wasm or recipes/recipes_native), or take one over from the old 6x repo. Use when asked to add, package, port or write a recipe.
---

# Add a recipe

The conventions are in `docs/development/adding_packages.md` (per build
system: CMake, pip, meson, Rust, R, Octave, Fortran) and the repo rules in
`AGENTS.md`. Read the section for the package's build system before writing
anything. This file is the order of work.

## 1. Find out what already exists

- `pixi run emforge list --json`: is the package (or its name under another
  recipe) already there? A recipe is known by its package name, not its folder.
- Is it in the old repo (`emscripten-forge/recipes`, branch `emscripten-6x`)?
  Then do not copy it by hand:
  `pixi run emforge port add recipes/recipes_wasm/<name>`. It records where
  the recipe came from, so later fixes can be merged with `emforge port update`.
- Is it on conda-forge? Use the same package name, the same split into
  outputs and, for R packages, a version conda-forge has natively.
- Which of its dependencies do we have? A missing library gets a recipe of its
  own first; do not build against a copy bundled in the sources.

## 2. Write the recipe

One can copy and paste from an existing recipe of the same kind and make the
needed changes:

| Kind | Example |
|---|---|
| C/C++ library, shared and static outputs | `recipes/recipes_wasm/zlib` |
| Python package with compiled code | `recipes/recipes_wasm/regex` |
| Python package with threads of its own | `recipes/recipes_wasm/numexpr` |

What a recipe must have:

- Source with `sha256`. Patches as files in `patches/`, each with a line on
  why it is needed.
- `${{ compiler("c") }}` / `${{ compiler("cxx") }}` for compiled code. That
  alone gives both flavors (with and without threads) and the ABI pin; never
  pin `emscripten-abi` by hand.
- No Python or R version in the recipe; `variant.yaml` has them.
- Shared libraries unversioned, with `run_exports`; static libraries in a
  `*-static` output.
- Tests: `generic-testing` always, plus a real test of the package. For a
  Python package that is `pytester` with a `test_<name>.py` that imports the
  package and computes something with a known result. A test that only checks
  that files exist is not enough. For threads see "Tests with threads" in
  `AGENTS.md`.
- `about` with license and license file, `extra: recipe-maintainers`.
- `extra: test-with: [<package>]`, one or two small packages that use this
  one: the pull request check builds and tests them too. Required for a
  native recipe; for others if their own tests cannot show that they work (a
  static library).
- If updates need a limit or belong together with other recipes:
  `extra: version-updates` (`docs/development/ci.md`).

A recipe that cannot be built with threads, or for one platform, says so with
`build: skip:` and a comment with the reason. Do not skip to make CI green.

## 3. Check it locally, start with one variant

The following builds the threaded version of the package, only for wasm32 and
Python 3.14 (for an R package: `--variant r_base=4.5`):

```bash
pixi run emforge lint
pixi run emforge build <name> --dry-run          # what would be built
pixi run emforge build <name> --platform emscripten-wasm32 \
    --flavor emscripten-mt --variant python=3.14
pixi run emforge verify
```

Build the threads flavor locally: it is the one that finds more.
When the one variant is building clean, try to build the other variants locally.
Once everything is passing locally, make the PR. When a build fails, use the
skill `fix-build`.

## 4. Open the pull request

- One recipe (or one group that only works together) per pull request, as a
  draft until CI is green.
- CI builds every variant of the changed recipes and comments a report. Read
  its "Worth a look" and the package sizes: a package far larger than
  expected usually ships tests, static libraries or a bundled dependency.
- What is special about the recipe goes into `notes/<recipe folder name>.md`
  in the same commit: a ported recipe that differs from the old one on
  purpose ("Changes"), a problem that stays ("Known issues"), what is to be
  fixed in the project itself ("Upstream").
- Say in the description what was built and tested locally and what only CI
  has checked.
- When it is ready, take it out of draft and set the label `automerge`: it is
  merged when all checks are green.
- Nothing is uploaded from a pull request. After the merge "Publish packages"
  uploads the packages the check built and signed; it builds again only what
  has none (`docs/development/ci.md`).

## Do not

- Edit the files in `ported/`.
- Mark a package `noarch` that only works on wasm.
- Raise the thread pool of a test to make it pass.
- Remove `-pthread` or other flags from a project's build files; the compiler
  does that per flavor.
