# Package graph

Every package on the channel and what it depends on, read live from the
channel's index (wasm32 and noarch). Blue: C/C++ libraries, green: Python
packages, orange: R packages, purple: our noarch packages, grey: dependencies
from conda-forge (one level). The layout runs in a web worker and settles while you watch; drag to
move, scroll to zoom, click a package to see what it needs and what needs it.

<p>
<input id="graph-search" list="graph-names" placeholder="find a package" style="width: 16em">
<datalist id="graph-names"></datalist>
<button id="graph-layout">pause layout</button>
<span id="graph-info">loading the channel's index …</span>
</p>
<progress id="graph-progress" style="width: 100%"></progress>
<div id="graph" style="height: 80vh; border: 1px solid #555; border-radius: 4px"></div>

<script type="module">
import Graph from "https://esm.sh/graphology@0.25";
import Sigma from "https://esm.sh/sigma@3";
import forceAtlas2 from "https://esm.sh/graphology-layout-forceatlas2@0.10";
import FA2Layout from "https://esm.sh/graphology-layout-forceatlas2@0.10/worker";

const channel = "https://prefix.dev/emscripten-forge/7x-experimental";
const colors = { c: "#66d9ef", python: "#a6e22e", r: "#fd971f", noarch: "#ae81ff", outside: "#75715e" };
// everything depends on these: they would only make huge hubs
const skip = name => name.startsWith("__") || ["emscripten-abi", "python_abi"].includes(name);
const info = document.getElementById("graph-info");
const progress = document.getElementById("graph-progress");

// the newest build of every package name
const newest = {};
for (const subdir of ["emscripten-wasm32", "noarch"]) {
  info.textContent = `loading the channel's index (${subdir}) …`;
  const index = await (await fetch(`${channel}/${subdir}/repodata.json`)).json();
  for (const record of Object.values({ ...index.packages, ...index["packages.conda"] })) {
    const known = newest[record.name];
    if (!known || (record.timestamp || 0) > (known.timestamp || 0)) newest[record.name] = { ...record, subdir };
  }
}

const graph = new Graph({ type: "directed" });
const kind = r => r.subdir === "noarch" ? "noarch"
  : /^(r-|bioconductor-)/.test(r.name) ? "r"
  : r.depends.some(d => d.split(" ")[0] === "python") ? "python" : "c";
const place = () => ({ x: Math.random() * 100, y: Math.random() * 100 });
for (const r of Object.values(newest)) {
  if (!skip(r.name)) graph.addNode(r.name, { label: r.name, kind: kind(r), color: colors[kind(r)], ...place() });
}
for (const r of Object.values(newest)) {
  if (skip(r.name)) continue;
  for (const dep of new Set(r.depends.map(d => d.split(" ")[0]))) {
    if (skip(dep) || dep === r.name) continue;
    if (!graph.hasNode(dep)) graph.addNode(dep, { label: dep, kind: "outside", color: colors.outside, ...place() });
    graph.mergeEdge(r.name, dep, { color: "rgba(128, 128, 128, 0.4)", size: 0.5 });
  }
}
// size: how many packages need it
graph.forEachNode(n => graph.setNodeAttribute(n, "size", 2 + 1.5 * Math.sqrt(graph.inDegree(n))));
document.getElementById("graph-names").innerHTML = graph.nodes().sort().map(n => `<option value="${n}">`).join("");

// what is shown: everything, or one package with what it needs and what needs it
let focus = null;
const near = new Set();
const renderer = new Sigma(graph, document.getElementById("graph"), {
  // (colours that read on the light and the dark theme)
  labelColor: { color: "#808080" }, labelRenderedSizeThreshold: 8, defaultEdgeType: "arrow",
  nodeReducer: (n, d) => !focus || near.has(n) ? (n === focus ? { ...d, highlighted: true, forceLabel: true } : { ...d, forceLabel: !!focus })
    : { ...d, color: "rgba(128, 128, 128, 0.15)", label: "", size: 2 },
  edgeReducer: (e, d) => !focus || graph.extremities(e).includes(focus) ? (focus ? { ...d, color: "#808080", size: 1 } : d)
    : { ...d, hidden: true },
});
const show = name => {
  focus = name && graph.hasNode(name) ? name : null;
  near.clear();
  if (focus) {
    near.add(focus);
    graph.forEachNeighbor(focus, n => near.add(n));
    const pos = renderer.getNodeDisplayData(focus);
    renderer.getCamera().animate({ x: pos.x, y: pos.y, ratio: 0.3 }, { duration: 500 });
    info.textContent = `${focus}: needs ${graph.outDegree(focus)}, needed by ${graph.inDegree(focus)}`;
  } else {
    info.textContent = `${graph.order} packages, ${graph.size} dependencies`;
  }
  renderer.refresh();
};
renderer.on("clickNode", ({ node }) => show(node === focus ? null : node));
renderer.on("clickStage", () => show(null));
document.getElementById("graph-search").addEventListener("change", e => show(e.target.value));

// the layout: ForceAtlas2 in a web worker; positions arrive while it runs
// (slowDown: smaller steps, the nodes do not jitter)
const layout = new FA2Layout(graph, { settings: { ...forceAtlas2.inferSettings(graph), barnesHutOptimize: graph.order > 500, slowDown: 10 } });
// sigma fits the view to the graph on every frame, so the view shakes while
// the layout runs: after a few seconds the view keeps that extent
setTimeout(() => {
  let [x0, x1, y0, y1] = [Infinity, -Infinity, Infinity, -Infinity];
  graph.forEachNode((n, { x, y }) => { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); });
  const mx = (x1 - x0) * 0.1, my = (y1 - y0) * 0.1;
  renderer.setCustomBBox({ x: [x0 - mx, x1 + mx], y: [y0 - my, y1 + my] });
}, 3000);
const button = document.getElementById("graph-layout");
// while it runs only the big nodes have labels (sigma picks the labels that
// fit anew every frame, so small ones would blink)
const start = () => { layout.start(); button.textContent = "pause layout"; renderer.setSetting("labelRenderedSizeThreshold", 14); };
const stop = () => { layout.stop(); button.textContent = "continue layout"; progress.remove(); renderer.setSetting("labelRenderedSizeThreshold", 8); };
button.addEventListener("click", () => layout.isRunning() ? stop() : start());
start();
setTimeout(() => layout.isRunning() && stop(), 60000);  // (settled by then)
show(null);
</script>
