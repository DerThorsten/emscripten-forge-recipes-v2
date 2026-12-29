# lazy-object-proxy

## Changes

- **lazy-object-proxy, msgspec, fast-histogram, pyclipper, pyroaring,
  marisa-trie**: as the rule above (`python` in build and host, `--no-build-isolation`,
  build tools such as `setuptools` in build); `${{ PYTHON }}` / `$PYTHON` in
  the scripts is `${PYTHON}`; fast-histogram calls pip with `${PIP_ARGS}`
  instead of `--no-deps -vvv`.
