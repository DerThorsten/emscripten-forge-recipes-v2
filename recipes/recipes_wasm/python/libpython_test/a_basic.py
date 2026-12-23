print("hello")
import sys, os, json, math
print("a:", sys.version)
print("a:", sys.platform, json.dumps({"pi": math.pi}), os.sep)
print("a: _emscripten_info", sys._emscripten_info)
