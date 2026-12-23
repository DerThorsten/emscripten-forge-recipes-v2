const path = require("node:path");
const nodeFs = require("node:fs");

const useRpy = !!process.env.USE_RPY;
const mountFonts = !!process.env.RTESTER_MOUNT_FONTS;
// Python for reticulate: the stdlib and lib/libpythonX.Y.so (the package
// `libpython`), which R loads with dlopen.
const mountPython = !!process.env.RTESTER_MOUNT_PYTHON;
// In node, system() of the wasm R starts real programs of this machine; in a
// browser nothing can run. With this, none is found.
if (process.env.RTESTER_NO_HOST_COMMANDS) {
  process.env.PATH = "/nonexistent";
}

const wasmRHome = "/R";
const hostRHome = path.join(process.env.PREFIX, "lib", "R");
const rExecDir = path.join(hostRHome, "bin", "exec");
const rLibDir = path.join(hostRHome, "lib");
const prefixLibDir = path.join(process.env.PREFIX, "lib");

// (not named locateFile: R's JavaScript, run with eval below, has its own)
const findFile = (file) => {
    const normalized = file.replace("$PREFIX", process.env.PREFIX);
    if (nodeFs.existsSync(normalized)) {
      return normalized;
    }
    const base = path.basename(normalized);
    for (const dir of [prefixLibDir, rExecDir, rLibDir]) {
      const candidate = path.join(dir, base);
      if (nodeFs.existsSync(candidate)) {
        return candidate;
      }
    }
    for (const dir of [prefixLibDir, rExecDir, rLibDir]) {
      const candidate = path.join(dir, normalized);
      if (nodeFs.existsSync(candidate)) {
        return candidate;
      }
    }
    for (const dir of [rExecDir, rLibDir]) {
      const candidate = path.join(dir, file);
      if (nodeFs.existsSync(candidate)) {
        return candidate;
      }
    }
    return path.join(rExecDir, file);
};

// R built with threads: emscripten starts each thread's worker from this
// file. A worker only needs R's own JavaScript and the way to find its
// libraries, nothing of the test set-up.
if (!require("node:worker_threads").isMainThread) {
  var Module = { locateFile: findFile };
  eval(nodeFs.readFileSync(path.join(rExecDir, "R"), "utf8"));
  return;
}

const rScriptPath = process.argv[2];
const rScriptBody = nodeFs.readFileSync(rScriptPath, "utf8");

const fname = path.basename(rScriptPath, ".R");

const rArgs = ["--no-restore", "--vanilla", "-e", `source("/${fname}.R")`];

var Module = {
  noInitialRun: true,
  locateFile: findFile,
  preRun: [() => {
    const copyTree = (srcRoot, dstRoot) => {
      Module.FS.mkdirTree(dstRoot);
      for (const entry of nodeFs.readdirSync(srcRoot, { withFileTypes: true })) {
        const src = path.join(srcRoot, entry.name);
        const dst = `${dstRoot}/${entry.name}`;
        if (entry.isDirectory()) {
          copyTree(src, dst);
        } else if (entry.isFile()) {
          Module.FS.writeFile(dst, nodeFs.readFileSync(src));
        }
      }
    };

    // R_HOME tree (etc, share, library, modules) and /lib for dynload paths.
    copyTree(hostRHome, wasmRHome);
    copyTree(rLibDir, "/lib");

    // copy test script to the root of the virtual FS so it can be executed by R.
    Module.FS.writeFile(`/${path.basename(rScriptPath)}`, rScriptBody);

    // r-base's Fontconfig configuration expects environment fonts at /fonts.
    // Keep this opt-in so unrelated R tests do not copy the complete font tree.
    if (mountFonts) {
      const hostFontsDir = path.join(process.env.PREFIX, "fonts");
      if (!nodeFs.existsSync(hostFontsDir)) {
        throw new Error(`RTESTER_MOUNT_FONTS is set but ${hostFontsDir} does not exist`);
      }
      copyTree(hostFontsDir, "/fonts");
    }

    // For RPY: mount Python stdlib so PYTHONHOME="/" resolves correctly.
    // RTESTER_MOUNT_PYTHON: the same, and the shared libpython next to it.
    if (useRpy || mountPython) {
      for (const entry of nodeFs.readdirSync(prefixLibDir, { withFileTypes: true })) {
        if (entry.isDirectory() && /^python\d/.test(entry.name)) {
          copyTree(path.join(prefixLibDir, entry.name), `/lib/${entry.name}`);
        } else if (mountPython && /^libpython.*\.so$/.test(entry.name)) {
          Module.FS.writeFile(`/lib/${entry.name}`, nodeFs.readFileSync(path.join(prefixLibDir, entry.name)));
        }
      }
    }
  }],
  onRuntimeInitialized() {
    Module.callMain(rArgs);
  },
};

const executableName = useRpy ? "RPY" : "R";
let glue = nodeFs.readFileSync(path.join(rExecDir, executableName), "utf8");
const envLiteral = JSON.stringify({
  R_HOME: wasmRHome,
  TZ: "UTC",
  ...(useRpy ? { PYTHONHOME: "/" } : {}),
});
glue = glue.replace("var ENV={};", `var ENV=${envLiteral};`);
eval(glue);
