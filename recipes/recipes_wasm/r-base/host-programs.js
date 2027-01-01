// emscripten JS library, linked into R's main module (MAIN_LDFLAGS).
// system() under node: emscripten starts the program with the environment and
// working directory of the node process. When R runs on the files of the
// machine (bin/Rnode.js sets Module.hostPrograms), the program gets R's own:
// what Sys.setenv() and setwd() changed is only known inside the wasm module.
addToLibrary({
  _emscripten_system__deps: ['$FS', '$UTF8ToString'],
  _emscripten_system: (command) => {
#if ENVIRONMENT_MAY_BE_NODE
    if (ENVIRONMENT_IS_NODE) {
      if (!command) return 1; // a shell is available
      var cmdstr = UTF8ToString(command);
      if (!cmdstr.length) return 0;
      var options = {shell: true, stdio: 'inherit'};
      if (Module['hostPrograms']) {
        options.cwd = FS.cwd();
        options.env = {};
        var p = Number(wasmExports['__environ'].value);
        for (p = {{{ makeGetValue('p', 0, '*') }}}; p && {{{ makeGetValue('p', 0, '*') }}}; p += {{{ POINTER_SIZE }}}) {
          var entry = UTF8ToString({{{ makeGetValue('p', 0, '*') }}});
          var eq = entry.indexOf('=');
          if (eq > 0) options.env[entry.slice(0, eq)] = entry.slice(eq + 1);
        }
      }
      var ret = require('node:child_process').spawnSync(cmdstr, [], options);
      // (wait status: exit code in the high byte; killed by a signal: SIGINT)
      return ret.status === null ? 2 : ret.status << 8;
    }
#endif
    if (!command) return 0; // no shell available
    return -{{{ cDefs.ENOSYS }}};
  },
});
