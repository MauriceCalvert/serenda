"""Build a dark, clickable call-graph site for a Python source tree.

Pipeline:  pyan3 (function-level .dot)  ->  parse  ->  per-view .dot  ->
Graphviz SVG  ->  inlined into a dark HTML page.

Output is a folder of self-contained HTML pages:
  cmap_overview.html          package-level force-directed map (click to drill)
  cmap_drill_<package>.html   one package's functions + boundary calls

Run (end-to-end -- scans the current tree's src/, builds, opens the overview):
  python build.py
  python build.py --no-open                # build without launching a browser
  python build.py --root path/to/src --out site --root-pkg driver --exclude common,tracer
"""
import argparse
import logging
import subprocess
import sys
import webbrowser
from pathlib import Path

_log: logging.Logger = logging.getLogger("callgraph")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import DotModel, package          # noqa: E402
from overview import build_overview          # noqa: E402
from drill import build_drill                # noqa: E402
from htmlwrap import wrap                     # noqa: E402

_REPO: Path = Path(__file__).resolve().parents[2]


def _render(dot_text: str, work: Path, stem: str, dot_bin: str) -> str:
    """Write a .dot, render it to SVG with Graphviz, return the SVG text.

    The layout engine (neato / dot) is set inside each .dot, so the `dot` binary
    dispatches correctly for every view.
    """
    dot_path: Path = work / f"{stem}.dot"
    svg_path: Path = work / f"{stem}.svg"
    dot_path.write_text(dot_text, encoding="utf-8")
    subprocess.run([dot_bin, "-Tsvg", str(dot_path), "-o", str(svg_path)], check=True)
    return svg_path.read_text(encoding="utf-8")


def _parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=_REPO / "src", help="source tree to analyse")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "out", help="output folder")
    ap.add_argument("--root-pkg", default="driver", help="entry package, highlighted as the hub")
    ap.add_argument("--exclude", default="common,tracer", help="comma-separated packages to omit entirely")
    ap.add_argument("--pyan", default="pyan3", help="pyan3 executable")
    ap.add_argument("--dot", default="dot", help="Graphviz dot executable")
    ap.add_argument("--no-open", action="store_true", help="do not open the overview in a browser")
    return ap


def main() -> None:
    args = _parser().parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    root: Path = args.root.resolve()
    assert root.is_dir(), f"--root {root} is not a directory"
    exclude: frozenset[str] = frozenset(p for p in args.exclude.split(",") if p)

    files: list[str] = [str(p) for p in sorted(root.rglob("*.py")) if "__pycache__" not in p.parts]
    assert files, f"no .py files under {root}"

    out: Path = args.out.resolve()
    work: Path = out / "_work"
    work.mkdir(parents=True, exist_ok=True)
    for stale in out.glob("cmap_*.html"):   # drop pages from a previous run (e.g. now-excluded packages)
        stale.unlink()

    flat: Path = work / "flat.dot"
    subprocess.run([args.pyan, *files, "--dot", "--colored", "--file", str(flat)],
                   check=True, stderr=subprocess.DEVNULL)
    model: DotModel = DotModel.parse(flat.read_text(encoding="utf-8"))

    overview_dot, sizes = build_overview(model, args.root_pkg, exclude)
    svg: str = _render(overview_dot, work, "cmap_overview", args.dot)
    overview_html: Path = out / "cmap_overview.html"
    overview_html.write_text(wrap(svg, "overview"), encoding="utf-8")

    packages: list[str] = sorted(sizes)
    for pkg in packages:
        drill_svg: str = _render(build_drill(model, pkg, exclude), work, f"cmap_drill_{pkg}", args.dot)
        (out / f"cmap_drill_{pkg}.html").write_text(wrap(drill_svg, "drill", pkg), encoding="utf-8")

    _log.info("built %d pages from %s in %s", len(packages) + 1, root, out)
    _log.info("  packages: %s", ", ".join(f"{p}({sizes[p]})" for p in packages))
    if not args.no_open:
        webbrowser.open(overview_html.as_uri())


if __name__ == "__main__":
    main()
