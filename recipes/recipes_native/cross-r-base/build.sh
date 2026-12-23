#!/bin/bash

set -eux

# Copy the [de]activate scripts to $PREFIX/etc/conda/[de]activate.d.
# This will allow them to be run on environment activation.
for TASK in "activate" "deactivate"
do
    mkdir -p "${PREFIX}/etc/conda/${TASK}.d"
    cp "${RECIPE_DIR}/${TASK}.sh" "${PREFIX}/etc/conda/${TASK}.d/${TASK}_z-${PKG_NAME}.sh"
done

# The Fortran compiler of R packages (set in activate.sh)
mkdir -p "${PREFIX}/bin"
cp "${RECIPE_DIR}/flang-weak-common" "${PREFIX}/bin/flang-weak-common"
chmod +x "${PREFIX}/bin/flang-weak-common"
