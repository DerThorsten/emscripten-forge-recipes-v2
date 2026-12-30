---
name: review-bump
description: Judge a version-update pull request of the emscripten-forge bot (branch bump/...) or one made by hand, and decide to merge, fix, limit or decline it. Use when asked to review, triage or merge version bumps.
---

# Review a version update

The bot (`emforge bump --pull-requests`, see `docs/development/ci.md`) changes
version, checksums and build number, nothing else. A green check says the new
version builds and passes the recipe's tests. This list is what the check
does not say.

The bot sets the label `automerge` on most of them: such a pull request is
merged by itself when all checks are green. To look at one first, remove the
label. Those without it wait for a person: a patch does not apply, or the
new version does not fit the pin in `variant.yaml`.

## 1. The pull request itself

- The description. If it starts with "Patches to fix before this can build",
  fix those on the bot's branch first.
- The checks on both wasm platforms. A pull request with a merge conflict
  runs no checks at all, without a message.
- The report comment: "Worth a look" (compiled files or dependencies that
  changed) and the sizes next to the build on the channel. A jump in size
  needs a reason (new bundled dependency, tests or docs shipped).

## 2. What the new version changes

Read the upstream changelog between the two versions. Look for:

- New, removed or changed dependencies and minimum versions (compare the
  recipe's requirements with the new `pyproject.toml`, `CMakeLists.txt`,
  `DESCRIPTION`). The bot does not touch requirements.
- A changed build system (setuptools to meson, a new Rust or Cython minimum).
- A new major version or a changed library ABI (soname). Then the dependents
  need a rebuild: step 3.
- A changed license.
- Patches in the recipe that upstream has merged: remove them.

## 3. What depends on it

```bash
pixi run emforge dependents <name>
```

- Does the new version fit the pin in `variant.yaml`? If not, `emforge lint`
  fails: replace the pin in the same pull request. After the publish the
  workflow "Migrate" opens the pull requests that rebuild the dependents (see
  "Migrations" in `docs/development/ci.md`). Keep the builds of the old
  version until then. If it fits but breaks something for the dependents, the
  pin is too wide: make it narrower.
- Does a dependent pin it tighter than the new version (`<2`, `==1.11`)?
  Update the dependent in the same pull request or limit the update.
- Recipes that only work together belong in one update group
  (`extra: version-updates: group`), so the bot updates them together.
- A native recipe and a wasm recipe of the same project (`recipes_native` and
  `recipes_wasm`) go to the same version in one pull request.
- R packages: do not go past the version conda-forge has natively; packages
  cross-built against it would not match.

## 4. Are the tests worth the green check

If the recipe's test only checks that files exist, or imports and nothing
more, the check says little. Add a real test in the same pull request (see
"Tests with threads" in `AGENTS.md` for packages with threads) or say in the
merge comment that the update is untested beyond the build.

## 5. Decide

| Result | Do |
|---|---|
| fine | set the label `automerge`; after the merge the publish run on `main` builds and uploads it |
| needs a fix | push the fix to the bot's branch (patch, requirement, test) and set the label `automerge` |
| does not fit the pin in `variant.yaml` | replace the pin on the bot's branch (step 3) and set the label `automerge` |
| not wanted | close it (that declines this version) and set `extra: version-updates: allow` with a `reason`, so the next version is not proposed either |

After a merge:

- Check the publish run on `main`. It stops at the first failed recipe; what
  comes after is `not run` and must be built again once the cause is fixed.
- While the channel is `7x-experimental`: delete the replaced build with the
  `delete` input of `publish-packages.yaml`. Always for a `pthreads` build,
  or the old one may be preferred. Not if the pin in
  `variant.yaml` changed: the old version stays until the migration is done.
- A wave of an update group: the next wave opens on its own when the
  packages of this one are on the channel.

## Do not

- Change a pin in the same pull request as the version, or rebuild all
  dependents in one: too much for one CI run, and one failure blocks the rest.
- Raise or lower build numbers by hand to force a rebuild of dependents.
- Merge several bumps of packages that depend on each other at the same
  moment; the later one builds against whatever is on the channel then.
