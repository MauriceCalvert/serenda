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

```sh
# analyse this repo's src/ into ./out/
python tools/callgraph/build.py

# analyse another tree / tune options
python tools/callgraph/build.py \
    --root ../serenda-wt/some-branch/src \
    --out  ./out \
    --root-pkg driver \
    --exclude common,tracer
```

Then open `out/cmap_overview.html` in a browser.

### Options

| flag | default | meaning |
|------|---------|---------|
| `--root` | `<repo>/src` | source tree to analyse |
| `--out` | `tools/callgraph/out` | output folder |
| `--root-pkg` | `driver` | entry package, highlighted gold as the hub |
| `--exclude` | `common` | comma-separated packages omitted as node, stub, and edge endpoint |
| `--pyan` / `--dot` | `pyan3` / `dot` | executables, if not on `PATH` |

`common` is excluded by default: it is a leaf utility every package calls, so it
adds edges to every node and obscures the real structure.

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

## Tests

```sh
python -m pytest tools/callgraph/callgraph_test.py
```

The fixture deliberately contains a `common` package with edges into it that the
exclusion logic must drop — so the exclusion checks fail if that regresses.
