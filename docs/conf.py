import json
import os
import shutil
from pathlib import Path

project = 'Emscripten-forge'
author = 'Emscripten-forge maintainers'
copyright = '2026'

extensions = [
    "myst_parser",
    "ablog",
    "sphinxext.opengraph",
]

exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

# Open Graph defaults
ogp_site_url = "https://emscripten-forge.org/"
ogp_site_name = project
ogp_image = "_static/og_image.png"
ogp_image_alt = "Emscripten-forge"
ogp_type = "website"
ogp_social_cards = {"enable": False}

_OGP_DEFAULT_DESCRIPTION = (
    "Conda packages and recipes for the emscripten-wasm32 and emscripten-wasm64 "
    "WebAssembly platforms."
)

# Per-page Open Graph overrides (MyST field lists conflict with ABlog's {post} directive)
_OGP_PAGE_META = {
    "blog/posts/r_shiny": {
        "og:type": "article",
        "og:image": "https://emscripten-forge.org/_static/og_image_r_shiny.png",
        "og:image:alt": "Emscripten-forge and Shiny",
        "og:description": (
            "Fully-static Shiny dashboards that run entirely in the browser with "
            "emscripten-forge, and can be published to GitHub Pages with a single "
            "template repository."
        ),
    },
    "blog/posts/wasm64": {
        "og:type": "article",
        "og:image": "https://emscripten-forge.org/_static/og_image_wasm64.png",
        "og:image:alt": "Emscripten-forge 6x with wasm32 and wasm64",
        "og:description": (
            "Emscripten-forge has migrated from 4x to 6x with Emscripten v6.0.8, "
            "and packages are now available for both emscripten-wasm32 and "
            "emscripten-wasm64."
        ),
    },
}
_OGP_PAGE_EXTRA_TAGS = {
    "blog/posts/r_shiny": [
        '<meta property="article:published_time" content="2026-10-09T00:00:00Z" />',
        '<meta property="article:author" content="Isabel Paredes" />',
        '<meta property="article:tag" content="r-lang" />',
    ],
    "blog/posts/wasm64": [
        '<meta property="article:published_time" content="2026-12-03T00:00:00Z" />',
        '<meta property="article:author" content="Isabel Paredes" />',
        '<meta property="article:tag" content="compiler" />',
        '<meta property="article:tag" content="wasm" />',
    ],
}

# Blog: any .md file in blog/posts is a post, ordered by the date in its {post} directive
blog_post_pattern = "blog/posts/*"
blog_title = f"{project} blog"
blog_authors = {
    "derthorsten": ("Thorsten Beier", "https://github.com/DerThorsten"),
    "wolfv": ("Wolf Vollprecht", "https://prefix.dev"),
    "IsabelParedes": ("Isabel Paredes", "https://github.com/IsabelParedes/")
}
post_date_format = "%Y-%m-%d"
post_date_format_short = "%Y-%m-%d"

_book_sidebar = ["navbar-logo.html", "icon-links.html", "search-button-field.html", "sbt-sidebar-nav.html"]
_blog_widgets = ["ablog/categories.html", "ablog/authors.html", "ablog/archives.html"]

html_css_files = ["custom.css"]
html_js_files = []
if os.environ.get("DOCS_ANALYTICS"):
    # Privacy-friendly analytics by Plausible, only enabled for deployed builds
    html_js_files += [
        ("https://plausible.io/js/pa-bn73BBhX5to7i8j6XrXy2.js", {"async": "async"}),
        (None, {"body": "window.plausible=window.plausible||function(){(plausible.q=plausible.q||[]).push(arguments)},"
                        "plausible.init=plausible.init||function(i){plausible.o=i||{}};plausible.init()"}),
    ]
html_static_path = ['assets']
html_sidebars = {
    "blog/posts/*": _book_sidebar[:3] + ["ablog/postcard.html"] + _book_sidebar[3:],
    "blog/index": _book_sidebar + _blog_widgets,
    "blog/archive": _book_sidebar + _blog_widgets,
    "blog/archive/**": _book_sidebar + _blog_widgets,
}
html_theme = "sphinx_book_theme"
html_theme_options = {
    "logo": {
        "alt_text": "Emscripten-forge logo",
        "image_dark": "assets/icon.svg",
        "image_light": "assets/icon.svg",
        "text": project,
    },
    "navbar_persistent": [],
    # (where this repo is now; change it when the repo moves to the organization)
    "repository_url": "https://github.com/DerThorsten/emscripten-forge-recipes-v2",
    "use_repository_button": True,
}
html_title = project
html_favicon = "assets/icon.svg"


def _write_status_page():
    """docs/development/status.md (not in git), from the JSON the website
    workflow writes into docs/_status: `emforge status` (status.json) and
    `emforge port status --easy` (port.json). Without them: a note."""
    docs = Path(__file__).parent
    data = docs / "_status"
    lines = ["# Status", ""]
    if not ((data / "status.json").is_file() and (data / "port.json").is_file()):
        lines.append("Written by the daily website build on CI (`emforge status`, "
                     "`emforge port status --easy`); not in a local build.")
    else:
        status = json.loads((data / "status.json").read_text())
        port = json.loads((data / "port.json").read_text())
        date = (data / "date.txt").read_text().strip() if (data / "date.txt").is_file() else "?"
        # wasm packages only: how many of what the recipes produce are on the channel
        packages = [p for p in status["packages"] if p["platform"].startswith("emscripten-")]
        have = sum(p["on_channel"] for p in packages)
        files = sorted(f"{p['platform']}/{p['name']}-{p['version']}-{p['build_string']}.conda" for p in packages)
        lines += [f'<p id="status-asof">As of {date} (rebuilt daily).</p>', "",
                  '<p id="live"><progress id="live-bar" value="0" max="1"></progress> '
                  '<span id="live-text">Updating from the channel and main …</span></p>', "",
                  "## Packages", "",
                  f'<progress id="pkg-bar" value="{have}" max="{len(packages)}" style="width: 100%"></progress>', "",
                  f'<p><b id="pkg-text">{have} of {len(packages)} wasm package files on '
                  f'{status["channel"]} ({100 * have // len(packages)} %)</b>: of all the builds '
                  "the recipes on main make. Builds the recipes do not make (yet) are not counted "
                  "here; they are the gaps below.</p>"]
        if (data / "list.json").is_file():
            lines += _gaps(json.loads((data / "list.json").read_text()), docs.parent)
        easy = port["easy"]
        ready = sum(r["ready"] for r in easy)
        ported = port["up_to_date"] + len(port["changed"]) + len(port["unknown"])
        total = ported + len(port["unported"])
        lines += ["", "## Porting from the old repo", "",
                  f'<progress id="port-bar" value="{ported}" max="{total}" style="width: 100%"></progress>', "",
                  f'<p><b id="port-text">{ported} of {total} recipes ported ({100 * ported // total} %).</b> '
                  f"Not ported yet: {len(port['unported'])}; {ready} of them are ready (everything they "
                  "need is ported), the others wait for what is named. Easiest first:</p>", "",
                  "| recipe | ready | own tests | waits for |", "|---|---|---|---|"]
        for r in easy:
            waits = r["needs"] + [f"{n} (does not solve)" for n in r.get("unavailable", [])]
            shown = ", ".join(waits[:6]) + (f", … ({len(waits)})" if len(waits) > 6 else "")
            lines.append(f"| `{r['recipe']}` | {'yes' if r['ready'] else ''} | "
                         f"{'yes' if r['own_tests'] else ''} | {shown} |")
        lines += ["", _LIVE.replace("FILES", json.dumps(files)).replace("CHANNEL", json.dumps(status["channel"]))
                  .replace("TOTAL", str(total))]
        if port["changed"]:
            lines += ["", "### Ported, but changed in the old repo since (`emforge port update`)", ""]
            lines += [f"- `{d}`" for d in port["changed"]]
    (docs / "development" / "status.md").write_text("\n".join(lines) + "\n")


# Run in the browser: the numbers above are from the daily build; this
# updates them from the channel's index and ported.json on main, as they are
# now. If a fetch fails, the daily numbers stay.
_LIVE = """<script>
(async () => {
  const files = FILES, channel = CHANNEL, total = TOTAL;
  const repo = "https://raw.githubusercontent.com/DerThorsten/emscripten-forge-recipes-v2/main/";
  const pct = (a, b) => Math.floor(100 * a / b);
  const platforms = [...new Set(files.map(f => f.split("/")[0]))];
  const bar = document.getElementById("live-bar"), text = document.getElementById("live-text");
  bar.max = platforms.length + 1;
  const step = what => { text.textContent = `Updating: ${what} …`; };
  try {
    const have = new Set();
    for (const platform of platforms) {
      step(`reading the channel's index for ${platform}`);
      const index = await (await fetch(`${channel}/${platform}/repodata.json`)).json();
      for (const name in index["packages.conda"] || {}) have.add(`${platform}/${name}`);
      bar.value += 1;
    }
    step("reading ported.json on main");
    const n = files.filter(f => have.has(f)).length;
    document.getElementById("pkg-bar").value = n;
    document.getElementById("pkg-text").textContent =
      `${n} of ${files.length} wasm package files on ${channel} (${pct(n, files.length)} %)`;
    const ported = await (await fetch(repo + "ported.json", {cache: "no-store"})).json();
    const p = Object.keys(ported).length;
    document.getElementById("port-bar").value = p;
    document.getElementById("port-text").textContent = `${p} of ${total} recipes ported (${pct(p, total)} %).`;
    // what was ported since: out of the list (it shows the old repo's folders)
    const sources = new Set(Object.values(ported).map(entry => entry.source));
    for (const code of document.querySelectorAll("td code"))
      if (sources.has(code.textContent)) code.closest("tr").remove();
    document.getElementById("live").remove();
    document.getElementById("status-asof").textContent +=
      ` Numbers updated just now from the channel and from main (${new Date().toLocaleString()}).`;
  } catch (e) {
    console.warn("status: live update failed, showing the daily numbers", e);
    bar.remove();
    text.textContent = "Live update failed; these are the numbers of the daily build.";
  }
})();
</script>"""


def _gaps(outputs: list[dict], repo: Path) -> list[str]:
    """Packages the recipes do not produce for every platform, threads flavor
    or Python (from `emforge list --json`): the ones a user may miss."""
    wasm = [o for o in outputs if o["platform"].startswith("emscripten-")]
    platforms = sorted({o["platform"] for o in wasm})
    def py(o):  # "3.14.* *_cp314" or "3.14.3" -> "3.14"
        return ".".join(o["variant"]["python"].split(".")[:2]) if "python" in o["variant"] else None

    pythons = sorted({py(o) for o in wasm} - {None})
    by_name = {}
    for o in wasm:
        by_name.setdefault(o["name"], []).append(o)
    rows = []
    for name, found in sorted(by_name.items()):
        gaps = []
        have = {o["platform"] for o in found}
        gaps += [f"{p.removeprefix('emscripten-')} build" for p in platforms if p not in have]
        have = {py(o) for o in found} - {None}
        if have:
            gaps += [f"python {p} build" for p in pythons if p not in have]
        # built without threads only, and with run requirements: does not
        # install with threads. (Header-only packages such as eigen or
        # pybind11_json need nothing at run time; one build fits both.)
        compilers = {o["variant"].get(k) for o in found for k in ("c_compiler", "cxx_compiler")}
        compiled = any(o["requirements"]["run"] for o in found)
        if compiled and "emscripten" in compilers and "emscripten-mt" not in compilers:
            gaps.append("threads build")
        if gaps:
            folder = Path(found[0]["recipe_dir"]).relative_to(repo / "recipes")
            rows.append(f"| {name} | {', '.join(gaps)} | `{folder}` |")
    lines = ["", f"### Gaps ({len(rows)})", "",
             "Builds no recipe makes: a package is there, but its recipe skips a platform, "
             "the threads flavor or a Python. Header-only and pure-Python packages fit both "
             "threads flavors with one build and are not listed.", ""]
    if not rows:
        return lines + ["None."]
    return lines + ["| package | missing | recipe |", "|---|---|---|"] + rows


_write_status_page()


def _copy_qtapp(app, exception):
    """Copy docs/qtapp to the same place in the HTML output, unchanged."""
    if exception is None and app.builder.format == "html":
        shutil.copytree(Path(app.srcdir) / "qtapp", Path(app.outdir) / "qtapp", dirs_exist_ok=True)


def _ogp_set_page_meta(app, pagename, templatename, context, doctree):
    """Feed sphinxext-opengraph before it runs (priority < 500)."""
    meta = dict(context.get("meta") or {})
    if pagename in _OGP_PAGE_META:
        meta.update(_OGP_PAGE_META[pagename])
    meta.setdefault("og:description", _OGP_DEFAULT_DESCRIPTION)
    context["meta"] = meta


def _ogp_append_extra_tags(app, pagename, templatename, context, doctree):
    """Append article:* tags after sphinxext-opengraph (which only emits og:*)."""
    extra = _OGP_PAGE_EXTRA_TAGS.get(pagename)
    if extra:
        context["metatags"] = context.get("metatags", "") + "\n".join(extra) + "\n"


def setup(app):
    app.connect("html-page-context", _ogp_set_page_meta, priority=400)
    app.connect("html-page-context", _ogp_append_extra_tags, priority=600)
    app.connect("build-finished", _copy_qtapp)
