"""Rebuild the workset-driven analysis against ``bach_clean.db`` instead of ``bach.db``.

WHY THIS EXISTS. The requantisation project repaired timing in ``bach_clean.db`` and left
``bach.db`` untouched (requantisation_spec 5.5). Everything mined through the workset path --
features, openings, form digests, and the gesture/grammar vocabulary downstream of them --
was therefore derived from the UNREPAIRED corpus: spec 2.2 measured 217,713 displaced onsets
there, with every dotted note distorted. Re-mining from the clean corpus is the point.

WHY IT REFUSES SOME WORKSETS. ``bach_clean.db`` is not a repaired copy of ``bach.db``; it is a
DIFFERENT corpus -- 882 pieces against 1883, filtered to JSB-only, in-period, 2-to-4-voice,
one movement per row. A workset repointed at it silently selects fewer pieces, and one of them
selects none at all. Measured 2026-07-27:

    bach_concerto    0 of 7 explicit ids survive   <- would analyse an EMPTY set
    bach_prelude    47 of 54 explicit ids survive
    bach_invention  14 -> 8 regex matches
    wtc_prelude     48 -> 41 regex matches

So this driver PREFLIGHTS every workset and reports the delta before running anything. A
regex family may be repointed automatically, because the regex re-evaluates against whatever
pieces exist and the loss is visible. An explicit-id family may NOT: its ids are ``bach.db``
row ids, and choosing a replacement set is re-curation -- a musical decision for the operator,
not an arithmetic one for a script. Those are reported and skipped.

    python -m analysis.rebuild_from_clean                 # preflight only, writes nothing
    python -m analysis.rebuild_from_clean --emit          # + write clean_<name>.yaml worksets
    python -m analysis.rebuild_from_clean --emit --run    # + run analysis.run on each

NOT COVERED, and not silently: the device/grammar extractors
(``analysis/device/{device_probe,extract_type_grammars,analyse}.py``) hardcode the filename
``bach.db`` against a configurable corpus dir, and ``gestures/tools/build_samples.py`` composes
``<composer>.db``. Pointing those at the clean corpus needs a code change in each, not a
wrapper. See finding #0201.
"""
from __future__ import annotations

import argparse
import os
import re
import sqlite3
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass

from analysis.io.worksets import Workset, default_corpus, load_workset

_CLEAN_DB = "bach_clean.db"
# bach_clean.db is derived from bach.db and holds Bach only. A workset over another
# composer has no business being repointed at it -- and the regexes are loose enough that
# it would not fail loudly: telemann_fantaisie's TWV family matches 24 BACH files by
# accident. Only bach.db worksets are candidates, and the rest are reported as such.
_SOURCE_DB = "bach.db"
_PREFIX = "clean_"
_HERE = os.path.dirname(os.path.abspath(__file__))
_WORKSET_DIR = os.path.join(_HERE, "worksets")


@dataclass(frozen=True)
class Delta:
    """What a workset would select on its own DB versus on the clean corpus."""

    workset:  Workset
    before:   int
    after:    int
    route:    str          # 'regex' | 'ids'

    @property
    def repointable(self) -> bool:
        """Repointable only if it is a BACH regex family that still selects something.

        Three independent gates, and each has a real counter-example in the corpus:
        another composer's set (telemann_fantaisie matches 24 Bach files by accident),
        an explicit-id set (bach_prelude loses 7 ids, bach_concerto all 7), and an empty
        result (bach_concerto again).
        """
        return (self.workset.db == _SOURCE_DB
                and self.route == "regex"
                and self.after > 0)


def _open_ro(path: str) -> sqlite3.Connection:
    assert os.path.isfile(path), f"corpus DB not found: {path!r}"
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def _regex_hits(conn: sqlite3.Connection, patterns: tuple[str, ...]) -> int:
    """Distinct indices a regex family selects -- the same group(1) the loader uses."""
    rows = conn.execute("SELECT sourceFile FROM vPiece").fetchall()
    found: set[str] = set()
    for pattern in patterns:
        rx = re.compile(pattern)
        for (source,) in rows:
            hit = rx.search(source) if source else None
            if hit:
                found.add(hit.group(1))
    return len(found)


def _id_hits(conn: sqlite3.Connection, pieces: tuple[int, ...]) -> int:
    holes = ",".join("?" * len(pieces))
    return conn.execute(
        f"SELECT COUNT(*) FROM tPiece WHERE ID IN ({holes})", pieces).fetchone()[0]


def measure(*, corpus: str) -> list[Delta]:
    """Preflight every descriptor: what it selects now, and what it would select clean."""
    clean_path = os.path.join(corpus, _CLEAN_DB)
    out: list[Delta] = []
    for name in sorted(os.listdir(_WORKSET_DIR)):
        if not name.endswith(".yaml") or name.startswith(_PREFIX):
            continue
        ws = load_workset(os.path.join(_WORKSET_DIR, name))
        own_path = os.path.join(corpus, ws.db)
        if not os.path.isfile(own_path):
            continue
        own, clean = _open_ro(own_path), _open_ro(clean_path)
        if ws.pieces:
            before, after, route = len(ws.pieces), _id_hits(clean, ws.pieces), "ids"
        else:
            before = _regex_hits(own, ws.index_patterns)
            after, route = _regex_hits(clean, ws.index_patterns), "regex"
        own.close()
        clean.close()
        out.append(Delta(workset=ws, before=before, after=after, route=route))
    assert out, f"no workset descriptors found under {_WORKSET_DIR!r}"
    return out


# Declarative verdict table (A001: rules are data, not an if-chain). Ordered: the first
# matching rule wins, and the final rule is total so the table cannot fall through.
_VERDICTS: tuple[tuple[Callable[[Delta], bool], Callable[[Delta], str]], ...] = (
    (lambda d: d.workset.db == _CLEAN_DB,
     lambda d: "already clean"),
    (lambda d: d.workset.db != _SOURCE_DB,
     lambda d: f"N/A -- {d.workset.db} is another composer, not derived from bach.db"),
    (lambda d: d.after == 0,
     lambda d: "REFUSED -- selects nothing on the clean corpus"),
    (lambda d: d.route == "ids",
     lambda d: f"REFUSED -- {d.before - d.after} ids gone; re-curation is a musical call"),
    (lambda d: d.after < d.before,
     lambda d: f"repoint, LOSING {d.before - d.after}"),
    (lambda d: True,
     lambda d: "repoint, no loss"),
)


def verdict(*, delta: Delta) -> str:
    """The first matching rule's message. Totality is asserted, not assumed."""
    hits = [message(delta) for matches, message in _VERDICTS if matches(delta)]
    assert hits, (
        f"no verdict rule matched {delta.workset.name!r} (db={delta.workset.db}, "
        f"route={delta.route}, {delta.after}/{delta.before}) -- _VERDICTS must be total; "
        f"its last entry is the catch-all and something has removed or reordered it."
    )
    return hits[0]


def report(deltas: list[Delta]) -> None:
    """Print the delta table. Loss is stated per workset, never aggregated away."""
    head = f"{'workset':22s} {'route':6s} {'own db':14s} {'before':>6s} {'clean':>6s}  verdict"
    print(head, file=sys.stdout)
    print("-" * 78, file=sys.stdout)
    for d in deltas:
        print(f"{d.workset.name:22s} {d.route:6s} {d.workset.db:14s} "
              f"{d.before:6d} {d.after:6d}  {verdict(delta=d)}", file=sys.stdout)


def emit(*, delta: Delta) -> str:
    """Write clean_<name>.yaml -- the same regex family, pointed at the clean corpus."""
    assert delta.repointable, (
        f"{delta.workset.name}: not repointable ({delta.route}, {delta.after} selected). "
        f"emit() must be called only for deltas that pass .repointable."
    )
    ws = delta.workset
    name = _PREFIX + ws.name
    path = os.path.join(_WORKSET_DIR, f"{name}.yaml")
    lines = [
        f"# {ws.name} re-pointed at {_CLEAN_DB} by analysis/rebuild_from_clean.py.",
        f"# Selects {delta.after} of the {delta.before} pieces the bach.db family finds --",
        "# bach_clean is a filtered corpus (JSB-only, in-period, 2-4 voice), not a repaired",
        "# copy, so the shortfall is EXPECTED and is recorded here rather than discovered",
        "# later. Regenerate with --emit; do not hand-edit.",
        f"name: {name}",
        f"db: {_CLEAN_DB}",
        "index_patterns:",
    ]
    lines += [f"  - '{p}'" for p in ws.index_patterns]
    if ws.tiebreak:
        lines.append(f"tiebreak: [{', '.join(ws.tiebreak)}]")
    if ws.named_token:
        lines.append(f"named_token: {ws.named_token}")
    lines.append(f"voice_roles: {ws.voice_roles}")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    return path


def run_one(*, workset: str, corpus: str) -> int:
    """Invoke analysis.run for one workset; return its exit code."""
    cmd = [sys.executable, "-m", "analysis.run", "--workset", workset, "--corpus", corpus]
    print(f"\n=== {' '.join(cmd)}", file=sys.stdout)
    return subprocess.run(cmd, cwd=os.path.dirname(_HERE), check=False).returncode


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Preflight and rebuild the workset analysis against bach_clean.db")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir holding the DBs")
    ap.add_argument("--emit", action="store_true", help="write clean_<name>.yaml descriptors")
    ap.add_argument("--run", action="store_true", help="run analysis.run on each emitted set")
    args = ap.parse_args()

    deltas = measure(corpus=args.corpus)
    report(deltas)

    movable = [d for d in deltas if d.repointable]
    blocked = [d for d in deltas
               if not d.repointable and d.workset.db == _SOURCE_DB]
    print(f"\nrepointable: {len(movable)}   blocked: {len(blocked)}", file=sys.stdout)
    for d in blocked:
        print(f"  BLOCKED {d.workset.name}: {d.route} route, {d.after}/{d.before} survive", file=sys.stdout)
    if not args.emit:
        print("\npreflight only -- nothing written. Add --emit to write descriptors.", file=sys.stdout)
        return

    for d in movable:
        print(f"wrote {emit(delta=d)}", file=sys.stdout)
    if not args.run:
        print("\nAdd --run to execute analysis.run on the emitted worksets.", file=sys.stdout)
        return

    failed = [d.workset.name for d in movable
              if run_one(workset=_PREFIX + d.workset.name, corpus=args.corpus) != 0]
    assert not failed, f"analysis.run failed for: {failed}"
    print(f"\nOK -- {len(movable)} workset(s) rebuilt from {_CLEAN_DB}.", file=sys.stdout)


if __name__ == "__main__":
    main()
