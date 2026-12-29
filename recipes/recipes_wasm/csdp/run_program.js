// node run_program.js <program> <input file> [arguments...]
// Runs an installed program with a copy of the input file in its file system.
const fs = require('fs');
const path = require('path');
const [program, input, ...args] = process.argv.slice(2);
const file = path.resolve(program);
const Module = {
  arguments: [input, ...args],
  preRun: () => Module.FS.writeFile(input, fs.readFileSync(input)),
};
const source = fs.readFileSync(file, 'utf8').replace(/^#!.*/, '');
new Function('Module', 'require', '__filename', '__dirname', source)(
  Module, require, file, path.dirname(file));
