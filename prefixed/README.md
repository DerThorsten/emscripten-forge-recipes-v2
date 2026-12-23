# Old recipes, fixed before they are ported

The hourly workflow `port-recipes.yaml` ports old recipes
(emscripten-forge/recipes, branch `emscripten-6x`) with `emforge port try`:
it copies each one in, builds and tests it in every variant, and keeps it
only if that passes. Many old recipes cannot pass unchanged.

A folder here is our fixed version of such a recipe, at the path it has in
the old repo:

    prefixed/recipes/recipes_wasm/<name>/recipe.yaml   (and all its other files)

`emforge port try` takes that folder in place of the old repo's (the whole
folder: copy every file the recipe needs, not only the changed ones). When
the recipe passes it moves to `recipes/` like any other ported recipe and
its folder here is deleted. When it fails it stays here, to be fixed again:
the job log of the port run says why.

Nothing here is rendered, linted or built by any other command. A folder of
a recipe that is already ported, or that the old repo does not have, is
ignored.

Each fix is also listed in `PORTING_CHANGES.md`, under "Fixed before
porting".
