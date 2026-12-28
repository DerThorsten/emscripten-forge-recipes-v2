// As M2-worker.js, without the terminal: runs one file of this folder
onmessage = async ({ data: name }) => {
  const code = await (await fetch('/tests/' + name)).text();
  self.Module = {
    thisProgram: '/m2/bin/M2-binary',
    arguments: ['-q', '--stop', '--silent', '/test.m2'],
    mainScriptUrlOrBlob: '/program/M2-binary.js',
    locateFile: (file) => '/program/' + file,
    preRun: [() => FS.writeFile('/test.m2', code)],
    print: (text) => postMessage(text),
    printErr: (text) => postMessage(text),
    onExit: (status) => postMessage({ status }),
  };
  importScripts('/program/M2.data.js', '/program/M2-binary.js');
};
