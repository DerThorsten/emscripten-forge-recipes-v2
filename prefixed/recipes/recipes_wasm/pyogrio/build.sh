#!/bin/bash
set -e
export GDAL_DATA=${PREFIX}/share/gdal
${PYTHON} -m pip install . ${PIP_ARGS}
