import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import createModule from "./test_main.js";
import { pythonTests, testCode } from "./python_tests.mjs";
// written by build_tests.sh: is this a core-only env (no extension outputs)?
// and the python version (X.Y)
import { coreOnly, pyVer } from "./test_config.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const PYTHON_ROOT = path.join(process.env.PREFIX, "lib", `python${pyVer}`);
const PYTHON_FS_ROOT = `/lib/python${pyVer}`;


function ensureVirtualFSPathForFile(Module, fsPath) {
  const filename = path.posix.basename(fsPath);
  const dirPath = path.posix.dirname(fsPath);

  // Create the directory structure in the virtual FS if it doesn't exist
  if (!Module.FS.analyzePath(dirPath).exists) {
    Module.FS.mkdirTree(dirPath);
  }
}

// copy the python files and the extension modules (lib-dynload/*.so, side
// modules that python dlopen's on import) into the emscripten FS
function copyPyFiles(Module, hostDir, fsDir) {
  for (const entry of fs.readdirSync(hostDir, { withFileTypes: true })) {
    const hostPath = path.join(hostDir, entry.name);
    const fsPath = path.posix.join(fsDir, entry.name);
    if (entry.isDirectory()) {
      Module.FS.mkdirTree(fsPath);
      copyPyFiles(Module, hostPath, fsPath);
    } else if (entry.isFile() && (entry.name.endsWith(".py") || entry.name.endsWith(".so"))) {
      ensureVirtualFSPathForFile(Module, fsPath);
      Module.FS.writeFile(fsPath, fs.readFileSync(hostPath));
    }
  }
}

const Module = await createModule({
  ENV: {
    "PYTHONHOME": "/",
    "PYTHONPATH": PYTHON_FS_ROOT,
  },
});


console.log("Copying Python files to Emscripten FS...");
copyPyFiles(
  Module,
  PYTHON_ROOT,
  PYTHON_FS_ROOT,
);
// lib-dynload exists in every install (in a core-only env without files):
// Python >= 3.15 warns on every start when it is missing
Module.FS.mkdirTree(`${PYTHON_FS_ROOT}/lib-dynload`);
console.log("Python files copied to Emscripten FS.");
// Everything is mounted now.


// --- call trampoline ---------------------------------------------------------
// (a second Py_Initialize resets _PyRuntime, the trampoline pointer is restored
// from a static on the next call, see patches/0017)
// C functions with 0..3 arguments are called through the trampoline
// (METH_NOARGS / METH_O / METH_VARARGS / METH_VARARGS|METH_KEYWORDS ...)
const trampoline_code = `
import math, itertools, operator
assert len([1, 2]) == 2                         # METH_O
assert "abc".upper() == "ABC"                   # METH_NOARGS
assert "a,b".split(",") == ["a", "b"]           # METH_FASTCALL|METH_KEYWORDS
assert sorted([3, 1, 2], reverse=True) == [3, 2, 1]
assert math.hypot(3, 4) == 5.0                  # METH_FASTCALL
assert dict(a=1)["a"] == 1
assert list(itertools.islice(itertools.count(), 3)) == [0, 1, 2]
assert operator.add(1, 2) == 3
assert {1: 2}.get(1) == 2
assert [1, 2].index(2) == 1
assert int("10", base=2) == 2
print("trampoline calls ok")
`;
const ret_trampoline = Module.ccall('run_python', 'number', ['string'], [trampoline_code]);
if (Number(ret_trampoline) !== 0) {
  throw new Error(`calls through the trampoline failed (return code ${ret_trampoline})`);
}

const pointer_size = Number(Module.ccall('pointer_size', 'number', [], []));
const uses_wasm_gc = Number(Module.ccall('uses_wasm_gc_trampoline', 'number', [], []));
const wasm_gc_supported = (() => {
  // a module with a wasm-gc struct type
  try {
    return WebAssembly.validate(new Uint8Array([
      0, 97, 115, 109, 1, 0, 0, 0, 1, 3, 1, 95, 0]));
  } catch (e) {
    return false;
  }
})();
const has_threads = Number(Module.ccall('has_threads', 'number', [], [])) === 1;
console.log(`pointer size ${pointer_size}, threads ${has_threads}, wasm-gc supported ${wasm_gc_supported}, wasm-gc trampoline used ${uses_wasm_gc === 1}`);
// threaded builds: known limitation, the wasm-gc trampoline module is not
// usable with shared memory / per-thread tables yet (JS trampoline is used)
if (wasm_gc_supported && uses_wasm_gc !== 1 && !has_threads) {
  throw new Error(`wasm${pointer_size * 8}: the wasm-gc call trampoline is not used (JS trampoline breaks JSPI stack switching)`);
}




let ret_code_0 = Module.ccall(
  'run_python',     // C function name
  'number',         // Return type
  ['string'],       // Argument types
  ["print('hello world')"] // Arguments
);
if (Number(ret_code_0) !== 0) {
  throw new Error(`Python code did not return the return code when no exception was raised. Expected 0, got ${ret_code_0}`);
}

ret_code_0 = Module.ccall(
  'run_python',     // C function name
  'number',         // Return type
  ['string'],       // Argument types
  ["import platform; print(platform.platform())"] // Arguments
);
if (Number(ret_code_0) !== 0) {
  throw new Error(`Python code did not return the return code when no exception was raised. Expected 0, got ${ret_code_0}`);
}
  


const ret_code = Module.ccall(
  'run_python',     // C function name
  'number',         // Return type
  ['string'],       // Argument types
  ["raise Exception('This is an expected test exception DONT WORRY')"] // Arguments
);
if (Number(ret_code) === 1) {
  console.log("Python code returned the expected return code when an exception was raised.");
}
else {
  throw new Error(`Python code did not return the return code when an exception was raised. Expected 1, got ${ret_code}`);
}


// --- plain python tests (python_tests.mjs) ------------------------------------
const failed = [];
for (const test of pythonTests) {
  if (test.pointerSize !== undefined && test.pointerSize !== pointer_size) {
    console.log(`=== ${test.name} (skipped, pointer size ${pointer_size})`);
    continue;
  }
  if (test.threads && !has_threads) {
    console.log(`=== ${test.name} (skipped, no threads)`);
    continue;
  }
  console.log(`=== ${test.name}`);
  const ret = Number(Module.ccall('run_python', 'number', ['string'], [testCode(test, coreOnly)]));
  if (ret !== 0) {
    failed.push(test.name);
  }
}
if (failed.length > 0) {
  throw new Error(`python tests failed: ${failed.join(", ")}`);
}
console.log(`all ${pythonTests.length} python tests passed (${coreOnly ? "core-only env" : "full env"})`);
// threaded builds: the pool workers keep node alive
process.exit(0);
