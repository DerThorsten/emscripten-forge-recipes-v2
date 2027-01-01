#!/bin/bash

set -eux

# Copy the [de]activate scripts to $PREFIX/etc/conda/[de]activate.d.
# This will allow them to be run on environment activation.
for TASK in "activate" "deactivate"
do
    mkdir -p "${PREFIX}/etc/conda/${TASK}.d"
    cp "${RECIPE_DIR}/${TASK}.sh" "${PREFIX}/etc/conda/${TASK}.d/${TASK}_z-${PKG_NAME}.sh"
done

# The Fortran compiler of R packages, and the file that tells R to use it
# (R_MAKEVARS_USER in activate.sh)
mkdir -p "${PREFIX}/bin" "${PREFIX}/share/${PKG_NAME}/bin"
cp "${RECIPE_DIR}/flang-weak-common" "${PREFIX}/bin/flang-weak-common"
chmod +x "${PREFIX}/bin/flang-weak-common"
echo "FC=flang-weak-common" > "${PREFIX}/share/${PKG_NAME}/Makevars"

# `R` and `Rscript` by name: the wasm R of the host environment. In a folder
# of their own (first in PATH, activate.sh), not in bin/: a recipe may still
# have a native R there.
for PROGRAM in R Rscript
do
    printf '#!/bin/bash\nexec "${PREFIX}/lib/R/bin/%s" "$@"\n' "${PROGRAM}" > "${PREFIX}/share/${PKG_NAME}/bin/${PROGRAM}"
    chmod +x "${PREFIX}/share/${PKG_NAME}/bin/${PROGRAM}"
done
