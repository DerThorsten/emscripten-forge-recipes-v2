# The config file of emcc, installed as opt/emsdk/upstream/emscripten/.emscripten.
#
# Without it emcc takes the first clang and wasm-opt on PATH. bin/clang of the
# environment is only a link to the clang of emscripten, and another package
# can replace that link (clang of conda-forge, needed by its R on macOS): emcc
# then compiled with a clang of another version.
import os

_upstream = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LLVM_ROOT = os.path.join(_upstream, 'bin')
BINARYEN_ROOT = _upstream
