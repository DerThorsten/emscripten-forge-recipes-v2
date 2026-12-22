// Load fs.js as cockle does and use its file system.
const path = require("path");
const factory = require(path.join(process.env.PREFIX, "bin", "fs.js"));

factory().then((m) => {
  for (const name of ["FS", "PATH", "ERRNO_CODES", "PROXYFS"]) {
    if (!m[name]) throw new Error(`${name} is not exported`);
  }
  m.FS.mkdir("/data");
  m.FS.writeFile("/data/hello.txt", "hello cockle");
  const text = m.FS.readFile("/data/hello.txt", { encoding: "utf8" });
  if (text !== "hello cockle") throw new Error(`read back: ${text}`);
  if (!m.FS.readdir("/data").includes("hello.txt")) throw new Error("readdir");
  console.log("cockle_fs ok");
}).catch((e) => {
  console.error(e);
  process.exit(1);
});
