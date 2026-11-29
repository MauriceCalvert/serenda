r"""The ANTI-COPY GATE on one composed piece: its HARD runs, its longest exact interval runs, its landmark report.

    .venv\Scripts\python.exe tools\analysis\anticopy_cli.py --slice <slice> --db <main>\corpus\canonical.db ^
        --note <piece.note> --trace <piece.trace>

(`docs/Tier3_Design/cello_prelude_passage.md` S7.8, S6.2.) The sources are every movement the slice's rule files
cite plus its population's form and idiom, read-only from `--db` by catalogue triple (the miners' convention). The
roots are the grid `data/mined/cello_preludes/chains.yaml` publishes, IMPORTED from its miner
(`tools/research/mine_cello_prelude_chains.py`), never copied; the miner is a flat tool, not a package, so it is loaded by
path. The exit status is 1 on a HARD hit and 0 otherwise -- a status, never a count. Everything else is REPORTED:
the reader (and Chaz) weigh it, and a registered piece's landmark lines must equal its committed list (S7.13).
"""
from __future__ import annotations

import importlib.util
import os
import sys
from types import ModuleType

import yaml

from analysis.anticopy.anticopy_gate import Verdict, trace_roots, verdict
from analysis.anticopy.anticopy_landmarks import Hit, landmark_hits, load_landmarks
from analysis.anticopy.anticopy_line import note_line
from analysis.anticopy.anticopy_sources import RootGrid, load_source, root_grid, slice_sources
from analysis.io.corpus_reader import open_ro
from analysis.io.tool_args import required_flag

_USAGE = ("python tools/analysis/anticopy_cli.py --slice <slice> --db <canonical.db> --note <piece.note> "
          "--trace <piece.trace>")
_TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CHAINS_NAME = "mine_cello_prelude_chains"
_CHAINS_MINER = os.path.join(_TOOLS, "research", f"{_CHAINS_NAME}.py")


def chains_miner() -> ModuleType:
    """The chains miner, loaded by path: the root grid lives in it and is imported, never copied. It is registered
    under its own name before it runs, as an import would register it: its dataclasses resolve their module there."""
    loaded = sys.modules.get(_CHAINS_NAME)
    if loaded is not None:
        return loaded
    spec = importlib.util.spec_from_file_location(_CHAINS_NAME, _CHAINS_MINER)
    assert spec is not None and spec.loader is not None, f"cannot load the chains miner at {_CHAINS_MINER}"
    module = importlib.util.module_from_spec(spec)
    sys.modules[_CHAINS_NAME] = module
    spec.loader.exec_module(module)
    return module


def chains_grid() -> RootGrid:
    """The root grid chains.yaml publishes, each source's positions asserted against the miner's own table."""
    miner = chains_miner()
    with open(miner._OUT, encoding="utf-8") as handle:
        chains = yaml.safe_load(handle)
    return root_grid(tables={n: miner._grid(n) for n in chains["meta"]["slice"]["numbers"]}, chains=chains)


def report(*, result: Verdict, hits: tuple[Hit, ...], unread: tuple[str, ...]) -> list[str]:
    """The gate's report, one finding a line."""
    lines = [f"HARD {r.source} ours {r.ours}-{r.ours + r.bars - 1} source {r.theirs}-{r.theirs + r.bars - 1} "
             f"({r.bars} bars){'' if r.rooted else ', UNROOTED: the source has no root there (fails closed)'}"
             for r in result.hard]
    lines += [f"CLEARED {r.source} ours {r.ours}-{r.ours + r.bars - 1} source {r.theirs}-{r.theirs + r.bars - 1} "
              f"({r.bars} bars: contour equal, roots differ)" for r in result.cleared]
    lines += [f"LONGEST {name} {size} (ours from note {ours}, source from note {theirs})"
              f"{' FLAGGED' if (name, size, ours, theirs) in result.flagged else ''}"
              for name, size, ours, theirs in result.longest]
    lines += [f"LANDMARK {h.role} ours {h.ours[0]}-{h.ours[1]} {h.source} "
              f"{', '.join(f'{a}-{b}' for a, b in h.theirs)}" for h in hits]
    lines.append(f"NO LANDMARK ROWS: {' '.join(unread) or 'none'}")
    lines.append(f"VERDICT: {len(result.hard)} HARD, {len(result.flagged)} flagged, {len(hits)} landmark hit(s)")
    return lines


def main(argv: list[str]) -> int:
    slice_name, db, note, trace_path = (required_flag(argv, flag, usage=_USAGE)
                                        for flag in ("--slice", "--db", "--note", "--trace"))
    names = slice_sources(slice_name=slice_name)
    grid, table = chains_grid(), load_landmarks()
    conn = open_ro(db)
    sources = tuple(load_source(conn, name=name, grid=grid) for name in names)
    line = note_line(note)
    with open(trace_path, encoding="utf-8") as handle:
        trace = handle.read()
    result = verdict(line=line, roots=trace_roots(trace, bars=len(line.bars)), sources=sources)
    hits = landmark_hits(trace=trace, table=table, sources=frozenset(names))
    unread = tuple(name for name in names if name not in {row.source for row in table})
    print(f"ANTICOPY {os.path.basename(note)}: slice {slice_name}, {len(sources)} sources, {len(line.bars)} bars")
    print("\n".join(report(result=result, hits=hits, unread=unread)))
    return 1 if result.hard else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
