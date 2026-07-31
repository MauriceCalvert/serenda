# callgraph — interactive call-graph explorer

Renders the Sérenda source tree as a **dark, clickable HTML call-graph site**:
a package-level overview you can drill into, down to per-function calls, with
every function linking back to its declaration in the source.

![overview → drill flow](.)

## What it produces

A folder of self-contained HTML pages (SVG inlined, no server needed):

| page | contents |
|------|----------|
| `cmap_overview.html` | one node per top-level package, sized by code volume; `uses` edges aggregated to package→package, coloured by caller, thickness ∝ number of call sites. Click a package to drill in. |
| `cmap_drill_<pkg>.html` | that package's functions/classes and the calls among them; every cross-package call collapsed to a **boundary folder** you can drill into; each function links to its source. |

Navigation (chrome is a CSS header, not baked into the SVG):
- **package node / boundary folder** → the target package's drill page
- **function node** → `vscode://` its declaration (`file:line`)
- **⌂ overview** (top-left) → back to the overview
- **fit width** → toggle natural size ↔ fit-to-window

## Usage

End-to-end: scans **the current tree's** `src/`, renders every page, and opens
the overview in your browser.

```sh
python tools/callgraph/callgraph_build.py            # build + open the overview
python tools/callgraph/callgraph_build.py --no-open  # build only, no browser

# analyse another tree / tune options
python tools/callgraph/callgraph_build.py \
    --root ../serenda-wt/some-branch/src \
    --out  ./out \
    --root-pkg driver \
    --exclude common,tracer
```

The generated pages are also written to `out/` (`cmap_overview.html` + one per
package) if you want to open them yourself.

### Options

| flag | default | meaning |
|------|---------|---------|
| `--root` | `<repo>/src` | source tree to analyse |
| `--out` | `tools/callgraph/out` | output folder |
| `--root-pkg` | `driver` | entry package, highlighted gold as the hub |
| `--exclude` | `common,tracer` | comma-separated packages omitted as node, stub, and edge endpoint |
| `--no-open` | (off) | build only; don't launch a browser |
| `--pyan` / `--dot` | `pyan3` / `dot` | executables, if not on `PATH` |

`common` and `tracer` are excluded by default: leaf utilities every package
touches, so they add edges to every node and obscure the real structure.

**Constants are not shown.** A call graph is about behaviour, so module-level
constants/variables (pyan `name` nodes -- whether a scalar or a big table like
`CHORD_TONES`) are dropped along with the edges that reference them. Otherwise a
constant-heavy module (`sg_constants`) fans out into an unreadable wall of leaf
nodes. Only functions and classes remain.

## Requirements

- [`pyan3`](https://github.com/Technologicat/pyan) — `pip install pyan3`
- [Graphviz](https://graphviz.org/) `dot` on `PATH`

## How it works

```
pyan3 (function-level .dot) ─▶ model.py (parse) ─▶ graphs.py (per-view .dot)
                                                        │
                        htmlwrap.py (dark HTML) ◀─ dot -Tsvg (render)
```

- `model.py` — parses pyan's dot; recovers each node's source `file:line` from its
  tooltip.
- `graphs.py` — `build_overview` (neato, force-directed) and `build_drill` (dot,
  hierarchical); the layout engine is set inside each `.dot`.
- `htmlwrap.py` — inlines the SVG into a dark themed shell; **the button lives in
  HTML/CSS, not the SVG**, so it is always correctly sized (an earlier
  SVG-injected button scaled with the drawing and blew up on large graphs).
- `theme.py` — all colours (bright palette for dark background).
- `build.py` — orchestrates the pipeline for every package.

Edge **direction is caller → callee** (pyan `uses`). Thickness counts distinct
static call sites, not runtime frequency.

### Caveat: static analysis misses calls

pyan resolves calls statically, so it cannot follow polymorphic dispatch
(`obj.method()` on an untyped variable), registries, callbacks, or dynamic
lookups. A function reached only that way looks **unconnected** even though it is
live — e.g. `composition_model.emit_warnings` is called via `model.emit_warnings(...)`
in `brief`, but pyan can't tell `model`'s type. Such isolated member nodes are
**hidden** in drill-downs (they were noise, not dead code). The upshot: absence
of an edge is not proof of absence of a call — confirm dead code with a source
grep, never from the graph alone.

## Tests

```sh
python -m pytest tools/callgraph/callgraph_test.py
```

The fixture deliberately contains a `common` package with edges into it that the
exclusion logic must drop — so the exclusion checks fail if that regresses.
