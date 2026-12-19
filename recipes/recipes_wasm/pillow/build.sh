#!/bin/bash
set -ex

export DISABLE_BCN=1

DISABLE_PLATFORM_GUESSING=1 ${PYTHON} -m pip install . ${PIP_ARGS} --no-build-isolation

rm -rf $PREFIX/bin
