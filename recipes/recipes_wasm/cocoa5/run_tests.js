// node run_tests.js <bin/cocoa5>
// Runs upstream's tests of the interpreter (src/CoCoA-5/tests, which are part
// of the packaged data) and one interactive session.
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const dir = path.resolve(process.argv[2]);

// node run_tests.js <bin/cocoa5> --run <arguments of the interpreter>
if (process.argv[3] === '--run') {
  const Module = {
    arguments: process.argv.slice(4),
    locateFile: (name) => path.join(dir, name),
    preRun: [() => {
      Module.ENV.LANG = Module.ENV.LC_ALL = 'C';
      Module.FS.mkdirTree('/src/CoCoA-5/tests');
      Module.FS.chdir('/src/CoCoA-5/tests');
      // A terminal as in the page: shows each character at once; reading a line
      // blocks the thread
      if (process.env.TERMINAL) {
        const tty = Module.TTY.default_tty_ops;
        tty.put_char = (_, c) => { fs.writeSync(1, Buffer.from([c])); };
        const char = Buffer.alloc(1);
        const clock = new Int32Array(new SharedArrayBuffer(4));
        let endOfLine;
        const read = Module.TTY.stream_ops.read;
        Module.TTY.stream_ops.read = (...args) => {
          endOfLine = false;
          return read(...args);
        };
        tty.get_char = () => {
          if (endOfLine) return null;
          for (;;) {
            try {
              if (!fs.readSync(0, char)) return null;
              endOfLine = char[0] === 10;
              return char[0];
            } catch (error) {
              if (error.code !== 'EAGAIN') throw error;
              Atomics.wait(clock, 0, 0, 10);
            }
          }
        };
      }
    }],
  };
  const file = path.join(dir, 'CoCoAInterpreter.js');
  const source = fs.readFileSync(path.join(dir, 'CoCoAInterpreter.data.js'), 'utf8') +
    '\n' + fs.readFileSync(file, 'utf8').replace(/^#!.*/, '');
  new Function('Module', 'require', '__filename', '__dirname', source)(Module, require, file, dir);
} else (async () => {
  const command = [__filename, dir, '--run', '--no-readline', '--no-preamble', '--packageDir', '../packages'];
  const run = (args, input) => spawnSync(process.execPath, [...command, ...args],
    { input, encoding: 'utf8', timeout: 600000 });
  const words = (text) => text.split(/\s+/).join(' ').trim();
  let failed = 0;
  const report = (name, ok, result) => {
    console.log(`${name}: ${ok ? 'ok' : 'FAILED'}`);
    if (!ok) {
      failed++;
      console.log(`exit code ${result.status}, signal ${result.signal}\n${result.stdout.slice(-3000)}\n${result.stderr.slice(-3000)}`);
    }
  };

  // Someone who types the next line when the prompt, a "#", is there
  const session = { stdout: '', stderr: '' };
  await new Promise((done) => {
    const child = spawn(process.execPath, command, { env: { ...process.env, TERMINAL: '1' }, timeout: 60000 });
    const lines = ['use R ::= QQ[x,y];\n', 'factor(x^2-y^2);\n', '6*7;\n'];
    child.stdout.on('data', (data) => {
      session.stdout += data;
      if (!session.stdout.endsWith('# ')) return;
      if (lines.length) child.stdin.write(lines.shift());
      else child.stdin.end();
    });
    child.stderr.on('data', (data) => { session.stderr += data; });
    child.on('close', (status, signal) => done(Object.assign(session, { status, signal })));
  });
  report('interactive', session.status === 0 && /42/.test(session.stdout) &&
    /x \+y/.test(session.stdout), session);

  // the libraries that upstream's tests do not use (they do use Normaliz)
  const libraries = run([], `use R ::= QQ[x,y];
println "frobby ", FrbDimension(ideal(x));
println "gfan ", GFanGetDimension(mat([[1,1,1]]), mat([[1,0,0]]));
println "gsl ", GslSingularValues(mat([[3,0],[0,4]]));
`);
  report('libraries', libraries.status === 0 && /frobby 1/.test(libraries.stdout) &&
    /gfan 2/.test(libraries.stdout) && /gsl .*4.*3/.test(libraries.stdout), libraries);

  const tests = path.resolve('src/CoCoA-5/tests');
  const names = /^TESTS=((?:.*\\\n)*.*)/m.exec(fs.readFileSync(path.join(tests, 'Makefile'), 'utf8'))[1]
    .match(/[\w-]+(?=\.cocoa5)/g);
  for (const name of names) {
    const expected = (extension) => {
      const file = path.join(tests, name + extension);
      return fs.existsSync(file) ? words(fs.readFileSync(file, 'utf8')) : '';
    };
    const result = run([name + '.cocoa5']);
    report(name, result.status === 0 && words(result.stdout) === expected('.out') &&
      words(result.stderr) === expected('.err'), result);
  }
  console.log(`${names.length + 2 - failed} of ${names.length + 2} tests passed`);
  process.exit(failed ? 1 : 0);
})();
