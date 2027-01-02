# Pull requests, CI and version updates

All logic is in `emforge`; the workflows only call it.

## What runs when

| Workflow | When | What it does |
|---|---|---|
| Test recipes | on every pull request | builds and tests the recipes the pull request changes; uploads nothing to the channel |
| Comment sizes | after every "Test recipes" run | writes the build report (failures, hints, build times, package sizes) as a comment on the pull request |
| Publish packages | on every push to `main` that changes a recipe | uploads the packages of the changed recipes to the channel: those "Test recipes" built and signed for the pull request, the others are built again; by hand with `missing`: builds what the channel does not have, without pull requests |
| Migrate | every 4 hours and after every publish | opens pull requests that rebuild the packages the channel does not have, and ones that move a pin to a newer version that is on the channel |
| Bump recipes | once a day; after every publish for the update groups | opens pull requests for newer upstream versions |
| Automerge | after every green "Test recipes" run and every 2 hours | merges the pull requests with the label `automerge` when all checks are green |
| Rerun | every 30 minutes | starts again the jobs GitHub dropped because it had no Mac runner, for runs somebody still waits for; starts the checks of pull requests that waited for another one |
| Build website | once a day, and when `docs/` changes (pull request or `main`) | builds this documentation and the status page; from `main` it publishes them to the GitHub Pages of the repo |

## A pull request

- Four linux jobs: one per wasm platform (`emscripten-wasm32`,
  `emscripten-wasm64`) and flavor (`emscripten`: without threads,
  `emscripten-mt`: with threads). Native jobs (linux, macOS) only if a native
  recipe changed. "Publish packages" has the same jobs.
- Each package belongs to one of the jobs. One without a flavor (noarch, or no
  compiler) goes with the first job that makes it, `emscripten`. The other jobs
  build it too if a changed package of theirs needs it, but do not upload it.
- Each job has only its own flavor of the packages it built. A test of a
  package that both flavor jobs build (`jax`: noarch, but from the same recipe
  as `jaxlib`) must not name a flavor (`emscripten-abi * pthreads_*`): it runs
  with the one of its job. A package that only one job builds (`psutil`) has to
  name both to be tested with both.
- A changed recipe is built even if its build number was not raised. Raise
  the build number when the channel already has that build.
- A pull request with a merge conflict runs no checks, without a message.
- The packages are never uploaded from a pull request. Each job signs the
  packages it built: GitHub keeps a statement that this run of "Test recipes"
  built the file. After the merge "Publish packages" uploads these files
  instead of building them a second time (`emforge build --reuse`), if all
  of this holds:
  - the pull request comes from a branch of this repo (one from a fork gets
    no signature; its packages are built again on `main`);
  - its last "Test recipes" run was green and is not older than 5 days;
  - the file names are the ones `main` renders to (a pin that changed on
    `main` in between gives other names);
  - GitHub confirms the signature.

  Anything else is built on `main` as before. The attestation on prefix.dev
  is made by "Publish packages" in both cases: it says who published the
  file. Who built it:
  `gh attestation verify <file> --repo DerThorsten/emscripten-forge-recipes-v2`.

### Test a recipe with the packages that use it

The check builds only what a pull request changes. A recipe can name packages
of other recipes that are to be built and tested with it:

```yaml
extra:
  test-with: [maturin-test]   # package names
```

When this recipe changes, by hand or by the bump bot, the check builds the
listed recipes after the changed ones, against the packages it just built. If
one fails, the check fails; the result says `test-with of <recipe>`. A native
recipe can list a wasm one: the wasm jobs build it.

- It is only a test. The packages go to `output/test-with/`: they are not in
  the package sizes of the report nor in the artifact, and "Publish packages" does not build
  them. A listed package that has to be rebuilt still needs a new build number.
- Every native recipe must list something; `emforge lint` fails otherwise.
- What a listed recipe lists itself is not built.
- A listed recipe that asks for an exact version of the changed package fails
  when that version changes.

To see what would be built: `pixi run emforge build --since origin/main
--platform emscripten-wasm32 --dry-run`.

### The build report

When "Test recipes" has ended, one comment on the pull request reports on it,
and the next run updates the same comment. The page of the run shows the same
report. It has, in this order:

- how many recipe builds passed, failed or were not run;
- each failed build with the end of its log;
- "Worth a look": a package without a compiled file although its recipe uses a
  compiler, fewer compiled files than before, new, gone or changed
  dependencies, a `.conda` file more than 20 % larger or smaller. These are
  hints, no check fails because of them;
- build times;
- package sizes: the `.conda` file and the files it installs, and both for the
  build on the channel it replaces ("new" if there is none).

Locally: `pixi run emforge build <package> --json > build.json`, then
`pixi run emforge sizes --json > sizes.json` and
`pixi run emforge report build.json sizes.json`.

- The comment is written by `comment-sizes.yaml`, which has write access and
  runs nothing of the pull request, so it works for pull requests from forks
  too. GitHub runs that file from `main` only: a change to it has no effect
  before it is merged, and cannot be tested in its own pull request.
- It is written with the repository secret `BOT_TOKEN` if there is one, else by
  `github-actions`. The token needs "Pull requests: write" on this repository,
  and its account must be allowed to edit comments of others if it takes over
  a comment that `github-actions` wrote.

### Try the packages of a pull request

Each job keeps its packages, their index and the build logs as an artifact for
5 days (`packages-<platform>-<flavor>`, for example
`packages-emscripten-wasm32-emscripten-mt` with threads;
`packages-native-ubuntu-latest`), also when a build failed:

```bash
gh run download <run id> --name packages-emscripten-wasm32-emscripten --dir /tmp/pr-channel
```

The folder works as a local channel, for example in the `environment.yml` of
a JupyterLite site. Serve it over HTTP for that
(`python -m http.server --directory /tmp/pr-channel`) and put
`http://127.0.0.1:8000` first in `channels`.

### A pull request that waits for another one

Open a pull request before what it needs is there, and say what it waits for
in a line of its description or of a comment:

```
@emscripten-forge-bot wait for #85
@emscripten-forge-bot wait for publish of #85
```

- `wait for #85`: until #85 is merged.
- `wait for publish of #85`: and until the packages of the recipes #85
  changed are in the index of the channel. Use this when the pull request is
  built with those packages.
- Several numbers in one line are possible (`#85 #90`).
- Only lines of people with write access and of the bot count.

While it waits, the job `wait` of "Test recipes" fails and says what is
missing; nothing is built, and "Automerge" leaves it alone. It has the label
`waiting-for-pr` meanwhile, which tells it from a pull request that really
failed. The workflow
"Rerun" looks every 30 minutes (`emforge wake`): when the wait is over it
merges `main` into the branch, which starts the checks. To end the wait by
hand, delete the line; the next "Rerun" starts the checks.

## Native packages for macOS

GitHub's macOS runners are not reliable for us: a macOS job that waited 15
minutes for a machine is dropped. The workflow "Rerun" starts such jobs
again every 30 minutes (`emforge rerun`): up to 10 times, for a day, as long
as the pull request is open and has no newer commit, and only if no other job
of the run failed. If that is not enough,
osx-arm64 packages are built on a developer Mac from the pull request's
branch and uploaded by hand after the merge:

```bash
pixi run emforge build <recipe folder> --platform native
pixi run emforge verify
pixi run emforge upload osx-arm64 --dry-run   # look at the list first
pixi run emforge upload osx-arm64
```

A pull request with a native recipe therefore shows a failed check when only
the macOS job was cancelled; look at the linux jobs.

## Version updates

The workflow "Bump recipes" runs `emforge bump --pull-requests` once a day
(and by hand, with a `limit` and a `dry-run` input); after packages were
published it only looks at the update groups (see below). For each recipe with a
newer upstream release it opens one pull request, at most 15 per run:

- branch `bump/<name>-<version>`, one commit: version, checksums, build
  number 0;
- the bot account opens it, so its checks run as for any pull request;
- a version that already has a pull request is not proposed again, also when
  that pull request was closed. Closing it declines the version.

A failed check usually means a patch of the recipe no longer applies. Fix it
on the bot's branch and set the label `automerge` if it is not there.

### Automatic merges

**A pull request with the label `automerge` is merged by itself when all its
checks are green.** The bot sets the label on its version updates (not if
patches have to be fixed first) and migrations. Set it on any other pull
request that is ready; that says you looked at it. To keep one from being
merged, remove the label.

The workflow "Automerge" runs `emforge automerge` after every green "Test recipes" run, every 2 hours (and by
hand, with a `limit` and a `dry-run` input). It merges all that are ready,
oldest first, each as one commit; "Publish packages" then
uploads as after any merge. The log of the run lists all
others with the label and the reason why they wait.

One is merged when all of this holds:

- it is no draft, not from a fork and has no conflict;
- every check succeeded or was skipped, and the jobs for both wasm platforms
  succeeded. If the macOS job of a native recipe was cancelled, build on a
  Mac and merge by hand (see above);
- the packages it needs are on the channel, and no other one with the label
  changes one of them. Such a pull request waits until the other one
  is merged and published. Its check is not run again then: it is built and
  tested with the new dependency when it is published. If it needs a new
  recipe of another pull request, set the label when that is published;
- only for those the bot opened: no other recipe asks for a version that
  excludes the new one, and there is no newer pull request for the same recipe.

It needs the secret `BOT_TOKEN` (with write access to contents and pull
requests): GitHub does not start "Publish packages" after a merge made with the
workflow's own token. Without the secret the workflow only prints what it
would merge.

A recipe says what it allows:

```yaml
extra:
  version-updates:
    allow: "<5"     # major (default), minor, patch, none, or a limit
    reason: why
    repo: https://github.com/owner/project   # where the tags are, if the
                                             # source url does not say
    group: passagemath   # recipes with the same group are updated together
```

If one recipe of a group cannot be updated, none is; the reason names it. A
large group is updated in waves of 10 recipes, in build order, each with its own
pull request. The next one is opened when the packages of the one before are on
the channel; until the last wave the channel has the group in both versions.
Closing the pull request of a wave stops the group until the next version.

A new minor version of numpy (2.5 -> 2.6) needs one change by hand on the
bot's branch: `numpy_version` in the recipe of `cross-python`, and its build
number. It keeps the numpy of the build environment at the version of ours
(`notes/cross-python.md`).

Not done by the bot: the LLVM packages (`allow: none`: they take too long to
build on CI, update them by hand in one pull request) and the pins in
`pins.yaml` (see below). It cannot update a
recipe whose version is computed.

`pixi run emforge bump --dry-run` lists what is out of date, what is skipped
and what it cannot tell, with the reason.

## Migrations: changing a pin

Every wasm package has a pin in `pins.yaml` (`emforge lint` fails
otherwise; `pixi run emforge pin` writes the missing ones). A new version that
fits the pin (1.5 for `1.*`) needs no migration: each recipe uses it from its
next build on.

A version that does not fit is published all the same: the pull request that
updates the package does not touch the pin, and its description says "Newer
than the pin". Nothing is built with the new version until the pin moves, and
the old version stays on the channel. Moving the pin is the migration:

1. When the new version is on the channel, "Migrate" opens a pull request that
   moves the pin and adds the migration file (branch `pin/<package>-<hash>`,
   label `migration`). It has the label `automerge` only if nothing else is
   built with the package; otherwise a person merges it. Closing it keeps the
   old version. By hand: `pixi run emforge pin <package>` moves the pin to the
   newest version (same width); add the file `migrations/<package>.yaml` in
   the same pull request:

   ```yaml
   package: zlib-static
   date: 2027-01-15
   ```

   It is needed because of static and header-only libraries (the lists
   `static` and `header_only` in `emforge.toml`): their code is inside the
   packages built with them. pillow is linked with `libpng-static`, which is
   built with `zlib-static`: pillow has to be built again, though its own pins
   did not change. The file says: what has the package's code inside and was
   built before `date` is built again. That goes through static and
   header-only packages and stops at the first other one (pillow is rebuilt,
   matplotlib, which only needs pillow, is not).
2. Merge it. The workflow "Migrate" (`emforge migrate --pull-requests`) does
   the rest. The packages built with that pin now have other file names, which
   are not on the channel, and those the migration file names are too old.
   For each recipe that can be built now it opens a pull request that
   raises the build number by 1: labels `migration` and `automerge`, branch
   `migrate/<package>-<hash>`, the pins that changed in the title. "Automerge"
   merges the green ones, and after each publish the next recipes follow.
3. When nothing is left, "Migrate" opens a pull request that deletes the
   migration file. Old builds stay on the channel.

To rebuild with a version that fits the pin (a security fix), a migration file
alone is enough.

- A red one: fix it on its branch; it is merged when it is green. Only what needs that
  recipe waits.
- One for a native recipe is only merged by itself if its macOS job succeeded.
  If GitHub cancelled that job, build on a Mac and merge by hand (see
  "Native packages for macOS" above). Missing osx-arm64 packages alone are not noticed: `pixi run emforge
  migrate` on a Mac lists them.
- Closing one leaves the recipe out until its version or a pin changes again.
- While a version update of a recipe is open, its migration waits: the
  update builds with the new pin too. So merge or close it.
- One that was merged but not published is not opened again; the log of
  "Migrate" names it. Look at its publish run.
- An added value (a new Python next to the old ones) would rebuild all
  variants this way. Run "Publish packages" by hand with `missing` instead, right after
  the merge; it builds only the new ones. ("Migrate" stops with an error if
  more than `max-missing` recipes have missing packages, as after a new Python.)
- Nobody else raises build numbers for a rebuild; a new version sets it to 0.

## Fixing a failed build

Do not start a long build from scratch for every try. A failed local build
keeps its folder `output/bld/rattler-build_<name>_<number>/`:

```bash
cd output/bld/rattler-build_<name>_<number>/work
source build_env.sh
ninja -C build        # or the command that failed; bash conda_build.sh for all
```

Fix the source there until it builds, carry the fix into the recipe (a
patch, `build.sh`), then run one clean `emforge build`. Only packages of a
clean build are uploaded. CI cannot continue a build: every push builds from
scratch.
