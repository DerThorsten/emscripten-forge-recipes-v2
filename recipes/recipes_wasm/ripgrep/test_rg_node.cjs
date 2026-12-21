// Runs rg.js (built with -sMODULARIZE) in node: files are written into the
// in-memory file system, then rg is called with arguments.
// `--sort path` / single files: rg then searches in one thread.
const assert = require('node:assert/strict');
const path = require('node:path');

const factory = require(path.join(process.env.PREFIX, 'bin', 'rg.js'));

async function rg(args, files = {}) {
  let out = '';
  let status = null;
  await factory({
    arguments: args,
    print: (line) => { out += line + '\n'; },
    printErr: (line) => { out += line + '\n'; },
    onExit: (code) => { status = code; },
    preRun: [(module) => {
      for (const [name, content] of Object.entries(files)) {
        module.FS.mkdirTree(path.dirname(name));
        module.FS.writeFile(name, content);
      }
    }],
  });
  return { out, status };
}

async function main() {
  let r = await rg(['--version']);
  assert.ok(r.out.startsWith(`ripgrep ${process.env.PKG_VERSION}`), r.out);

  r = await rg(['--pcre2-version']);
  assert.match(r.out, /PCRE2/);

  const fruit = 'apple\nbanana\ncherry\norange\nmango\n';
  r = await rg(['-n', 'an', '/work/fruit.txt'], { '/work/fruit.txt': fruit });
  assert.equal(r.out, '2:banana\n4:orange\n5:mango\n');
  assert.equal(r.status, 0);

  r = await rg(['-N', 'kiwi', '/work/fruit.txt'], { '/work/fruit.txt': fruit });
  assert.equal(r.out, '');
  assert.equal(r.status, 1);

  // file sizes come from stat() (they were read as 0 on wasm64 when Rust's
  // libc `struct stat` did not match emscripten's)
  r = await rg(['-l', '--max-filesize', '10', '--sort', 'path', 'an', '/work/sizes'], {
    '/work/sizes/big.txt': fruit,
    '/work/sizes/small.txt': 'an\n',
  });
  assert.equal(r.out, '/work/sizes/small.txt\n');

  // lookahead needs the PCRE2 engine (pcre2-static)
  r = await rg(['-N', '-P', 'foo(?=bar)', '/work/words.txt'], { '/work/words.txt': 'foobar\nfoobaz\n' });
  assert.equal(r.out, 'foobar\n');

  // a directory, hidden and ignored files
  r = await rg(['-l', 'needle', '--sort', 'path', '/work/app'], {
    '/work/app/.ignore': 'build/\n',
    '/work/app/build/output.txt': 'needle\n',
    '/work/app/src/main.txt': 'needle\n',
    '/work/app/src/.hidden.txt': 'needle\n',
  });
  assert.equal(r.out, '/work/app/src/main.txt\n');

  console.log('ripgrep: all tests passed');
}

main().then(() => process.exit(0), (error) => { console.error(error); process.exit(1); });
