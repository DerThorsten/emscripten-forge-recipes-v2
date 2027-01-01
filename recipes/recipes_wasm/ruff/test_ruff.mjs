import assert from 'node:assert/strict';

export async function version({ shell }) {
  assert.equal(await shell.run('ruff --version'), `ruff ${process.env.PKG_VERSION}\n`);
  assert.equal(await shell.exitCode(), 0);
}

export async function lintError({ shell }) {
  await shell.run('echo "import os" > bad.py');
  const output = await shell.run('ruff check --no-cache --isolated bad.py');
  assert.match(output, /^F401/m);
  assert.match(output, /--> .*bad\.py:1:8/);
  assert.match(output, /Found 1 error\./);
  assert.equal(await shell.exitCode(), 1);
}

export async function lintClean({ shell }) {
  await shell.run('echo "x = 1" > good.py');
  const output = await shell.run('ruff check --no-cache --isolated good.py');
  assert.match(output, /All checks passed!/);
  assert.equal(await shell.exitCode(), 0);
}

// A folder: the walk over the files, and several files for the thread pool.
export async function lintFolder({ shell }) {
  await shell.run('mkdir many');
  for (let i = 0; i < 8; i++) {
    await shell.run(`echo "import os" > many/mod${i}.py`);
  }
  const output = await shell.run('ruff check --no-cache --isolated many');
  assert.match(output, /--> .*mod7\.py:1:8/);
  assert.match(output, /Found 8 errors\./);
  assert.equal(await shell.exitCode(), 1);
}

export async function format({ shell }) {
  await shell.run('echo "x=1" > fmt.py');

  let output = await shell.run('ruff format --no-cache --isolated --check fmt.py');
  assert.match(output, /1 file would be reformatted/);
  assert.equal(await shell.exitCode(), 1);

  output = await shell.run('ruff format --no-cache --isolated fmt.py');
  assert.match(output, /1 file reformatted/);
  assert.equal(await shell.exitCode(), 0);

  assert.equal(await shell.run('cat fmt.py'), 'x = 1\n');

  output = await shell.run('ruff format --no-cache --isolated --check fmt.py');
  assert.match(output, /1 file already formatted/);
  assert.equal(await shell.exitCode(), 0);
}
