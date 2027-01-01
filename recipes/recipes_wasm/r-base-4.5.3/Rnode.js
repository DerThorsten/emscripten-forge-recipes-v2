// node Rnode.js <R arguments>: the wasm R as a program of this machine.
// Started by bin/R (which sets R_HOME), so `R CMD INSTALL` and `Rscript`
// work without a native R:
// - R sees the files of the machine, at the same paths (NODEFS)
// - R gets the environment, arguments and working directory of the process
// - system() and pipes start real programs (host-programs.js, sys-unix.c)
// In a browser, and in r-wasm-tester, R is started without this file and
// none of it applies.
(function () {
  const nodeFs = require("node:fs");
  const path = require("node:path");

  const rHome = process.env.R_HOME;
  const libDirs = [path.join(rHome, "bin", "exec"), path.join(rHome, "lib"), path.resolve(rHome, "..")];

  var Module = {
    locateFile: (file) => {
      if (nodeFs.existsSync(file)) return file;
      for (const dir of libDirs) {
        const candidate = path.join(dir, path.basename(file));
        if (nodeFs.existsSync(candidate)) return candidate;
      }
      return path.join(libDirs[0], file);
    },
  };
  const glue = nodeFs.readFileSync(path.join(rHome, "bin", "exec", "R"), "utf8");

  // R built with threads: emscripten starts each thread's worker from this file.
  if (!require("node:worker_threads").isMainThread) {
    eval(glue);
    return;
  }

  Module.noInitialRun = true;
  // (read by host-programs.js: system() with R's environment and directory)
  Module.hostPrograms = true;
  Module.preRun = [() => {
    Object.assign(ENV, process.env, { R_WASM_HOST_PROGRAMS: "1" });
    // NODEFS lists a folder without "." and "..", which R counts on
    // (`length(dir("inst", all.files = TRUE)) > 2`: else inst/ is skipped)
    const readdir = NODEFS.node_ops.readdir;
    NODEFS.node_ops.readdir = (node) => [".", "..", ...readdir(node)];
    // every folder of the machine's root at the same path; a link there
    // (macOS: /tmp, /var, /etc) as the same link
    for (const entry of nodeFs.readdirSync("/", { withFileTypes: true })) {
      const dir = "/" + entry.name;
      if (dir === "/dev" || dir === "/proc") continue;
      try {
        if (entry.isSymbolicLink()) {
          if (FS.analyzePath(dir).exists) FS.rmdir(dir);
          FS.symlink(nodeFs.readlinkSync(dir), dir);
        } else if (entry.isDirectory()) {
          FS.mkdirTree(dir);
          FS.mount(NODEFS, { root: dir }, dir);
        }
      } catch (e) {
        // (a folder that cannot be read is not needed either)
      }
    }
    FS.chdir(process.cwd());
  }];
  Module.onRuntimeInitialized = () => Module.callMain(process.argv.slice(2));

  // emscripten's stdin always is a terminal: R would take `echo ... | R`
  // (R CMD INSTALL) for an interactive session and exit with status 0 after
  // an error. A stdin that is not a terminal is read as a plain device.
  if (!process.stdin.isTTY) {
    const buffer = Buffer.alloc(65536);
    let pos = 0;
    let len = 0;
    Module.stdin = () => {
      if (pos >= len) {
        pos = 0;
        try {
          len = nodeFs.readSync(0, buffer, 0, buffer.length, null);
        } catch (e) {
          if (e.code !== "EOF") throw e;
          len = 0;
        }
        if (!len) return null;
      }
      return buffer[pos++];
    };
  }

  // emscripten prints a line when it is complete and drops an unfinished one
  // at exit: `Rscript -e 'cat(x)'` would print nothing. Write the bytes
  // ourselves, the rest when the process ends.
  const writer = (fd) => {
    let bytes = [];
    const flush = () => {
      let data = Buffer.from(bytes);
      bytes = [];
      while (data.length) {
        try {
          data = data.subarray(nodeFs.writeSync(fd, data));
        } catch (e) {
          if (e.code !== "EAGAIN") throw e;
        }
      }
    };
    process.on("exit", flush);
    return (byte) => {
      if (byte !== null) bytes.push(byte);
      if (byte === null || byte === 10) flush();
    };
  };
  Module.stdout = writer(1);
  Module.stderr = writer(2);

  eval(glue);
})();
