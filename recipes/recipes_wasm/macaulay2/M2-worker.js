// The page's worker from Macaulay2-web-assets, plus mainScriptUrlOrBlob: the
// threads load M2-binary.js, not this file.
importScripts("https://cdn.jsdelivr.net/npm/xterm-pty@0.9.4/workerTools.js");

onmessage = (msg) => {
  self.Module = {
    thisProgram: "/m2/bin/M2-binary",
    mainScriptUrlOrBlob: new URL("M2-binary.js", self.location.href).href,
    preRun: [],
  };
  importScripts("M2.data.js");
  importScripts("M2-binary.js");

  emscriptenHack(new TtyClient(msg.data));
};
