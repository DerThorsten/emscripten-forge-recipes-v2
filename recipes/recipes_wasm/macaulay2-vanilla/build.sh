#!/usr/bin/env bash
set -euxo pipefail

# The recipe of macaulay2, which installs into bin/$PKG_NAME
export RECIPE_DIR="${SRC_DIR}/macaulay2"
bash "${RECIPE_DIR}/build.sh"
