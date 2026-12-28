// node run_tests.js <bin/macaulay2> <threads: 0 or 1>
// Runs Macaulay2 as the page does, with the packaged data, and compares known
// results.
const { spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const dir = path.resolve(process.argv[2]);

// node run_tests.js <bin/macaulay2> --run <cores> <file with Macaulay2 code>
if (process.argv[3] === '--run') {
  const cores = Number(process.argv[4]);
  const workers = new Set();
  const worker_threads = require('worker_threads');
  class CountedWorker extends worker_threads.Worker {
    constructor(...args) {
      super(...args);
      workers.add(this);
    }
  }
  // What a page reports: as many cores as given
  const os = { ...require('os'), cpus: () => require('os').cpus().slice(0, 1).flatMap((cpu) => Array(cores).fill(cpu)), availableParallelism: () => cores };
  Object.defineProperty(globalThis, 'navigator', { value: { hardwareConcurrency: cores }, configurable: true });
  const load = (name) => {
    name = name.replace(/^node:/, '');
    if (name === 'os') return os;
    if (name === 'worker_threads') return { ...worker_threads, Worker: CountedWorker };
    return require(name);
  };
  const Module = {
    thisProgram: '/m2/bin/M2-binary',
    arguments: ['-q', '--stop', '--silent', '/test.m2'],
    mainScriptUrlOrBlob: path.join(dir, 'M2-binary.js'),
    locateFile: (name) => path.join(dir, name),
    preRun: [() => Module.FS.writeFile('/test.m2', fs.readFileSync(process.argv[5]))],
    onExit: () => console.log(`workers: ${workers.size}`),
  };
  const file = path.join(dir, 'M2-binary.js');
  const source = fs.readFileSync(path.join(dir, 'M2.data.js'), 'utf8') +
    '\n' + fs.readFileSync(file, 'utf8').replace(/^#!.*/, '');
  new Function('Module', 'require', '__filename', '__dirname', source)(Module, load, file, dir);
} else {
  const threads = process.argv[3] === '1';
  const code = (name) => path.join(__dirname, 'tests', name + '.m2');
  // name, cores, most workers
  const runs = [
    ['algebra', 1, threads ? 1 : 0],
    ['algebra', 2, threads ? 4 : 0], // a page: pool of 4, half of it reported as cores
    ['algebra', 8, threads ? 16 : 0],
    threads ? ['tasks', 2, 4] : ['no_tasks', 1, 0],
  ];
  let failed = 0;
  for (const [name, cores, most] of runs) {
    const result = spawnSync(process.execPath,
      ['--max-old-space-size=4096', __filename, dir, '--run', String(cores), code(name)],
      { encoding: 'utf8', timeout: 900000 });
    const workers = Number(/workers: (\d+)/.exec(result.stdout)?.[1]);
    const ok = result.status === 0 && /all checks passed/.test(result.stdout) &&
      workers <= most && (!threads || workers > 0);
    console.log(`${name}, ${cores} cores: ${ok ? 'ok' : 'FAILED'} (${workers} workers, at most ${most})`);
    if (!ok) {
      failed++;
      console.log(`exit code ${result.status}, signal ${result.signal}\n${result.stdout.slice(-4000)}\n${result.stderr.slice(-4000)}`);
    }
  }
  process.exit(failed ? 1 : 0);
}
