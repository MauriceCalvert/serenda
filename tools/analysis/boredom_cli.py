"""CLI for the boredom dashboard (A010: src/ is library code, entry points live here).

Three modes, all reporting through one instrument:

    --bach      profile the mined slice and print Bach's band
    --note P    profile a render and place it against that band
    --mutants   profile the five dead pieces and print the verdict table

The Bach side needs `canonical.db`, which is gitignored and MAIN-CHECKOUT ONLY, so from a
worktree point `--corpus` (or $SERENDA_CORPUS) at the main checkout's `corpus/`. The DB is
opened READ-ONLY, and a `-wal`/`-shm`/`-journal` sidecar is REFUSED rather than worked
around: it means a writer is mid-run or a crashed writer left a corpse (#0200), and a
stale WAL silently corrupts what a reader sees. That is the operator's call, never this
tool's guess.

**Metre discipline.** Bar-shape recurrence at a distance is not comparable across metres,
so the slice is restricted to ONE metre (default 4/4) rather than pooled, and the report
says which.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from fractions import Fraction

from analysis.io.corpus_reader import Piece, open_ro
from analysis.piece.piece_boredom import Profile
from analysis.io.canonical_reader import load_movement
from analysis.io.note_reader import load_note
from analysis.io.selection import default_corpus
from analysis.piece.piece_boredom_types import Unchecked
from analysis.piece.piece_dashboard import Band, bands, verdict
from analysis.piece.piece_boredom_report import (
    band_lines, mutant_lines, profile_lines, profile_rows,
)

_SIDECARS: tuple[str, ...] = ("-wal", "-shm", "-journal")
_DEFAULT_METRE: str = "4/4"
_FEATS = "data/mined/{slice}/payload/feats/*.json"


def _assert_no_sidecar(db_path: str) -> None:
    """Refuse a DB another process may be mid-write on (#0200)."""
    present = [s for s in _SIDECARS if os.path.exists(db_path + s)]
    assert not present, (
        f"{os.path.basename(db_path)} has {', '.join(present)} beside it: another session "
        f"is mid-write, or a crashed writer left a corpse. Reading now can see a stale or "
        f"torn state. Adjudicate it -- this tool will not guess."
    )


def _bar_len(metre: str) -> float:
    """Whole notes per bar from a `num/den` string, exactly (no float division of ints)."""
    num, den = metre.split("/")
    return float(Fraction(int(num), int(den)))


def _feats(slice_name: str, metre: str) -> list[dict]:
    """The slice's per-movement feature records, restricted to one metre."""
    paths = sorted(glob.glob(_FEATS.format(slice=slice_name)))
    assert paths, (
        f"no feats under {_FEATS.format(slice=slice_name)} -- is {slice_name!r} a mined "
        f"slice? (data/mined/<slice>/payload/feats/)")
    records = [json.load(open(p, encoding="utf-8")) for p in paths]
    return [r for r in records if r.get("metre") == metre]


def _bach_profiles(corpus: str, db: str, slice_name: str,
                   metre: str) -> "tuple[list[Profile], list[str]]":
    """Profiles for every movement of the slice in `metre`, plus the refusals."""
    db_path = os.path.join(corpus, db)
    _assert_no_sidecar(db_path)
    conn = open_ro(db_path)
    kept: list[Profile] = []
    refused: list[str] = []
    bar_len = _bar_len(metre)
    for record in _feats(slice_name, metre):
        piece: Piece = load_movement(conn, int(record["n"]))
        got = profile_rows(piece.rows, bar_len)
        if isinstance(got, Unchecked):
            refused.append(f"{record['n']}: {got.reason}")
        else:
            kept.append(got)
    return kept, refused


def main() -> None:
    ap = argparse.ArgumentParser(description="Whole-piece boredom dashboard (T0b).")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    ap.add_argument("--db", default="canonical.db")
    ap.add_argument("--slice", default="preludes", help="mined slice under data/mined/")
    ap.add_argument("--metre", default=_DEFAULT_METRE, help="ONE metre; never pooled")
    ap.add_argument("--note", default="", help="a render's .note to place against the band")
    ap.add_argument("--mutants", action="store_true", help="run the five dead pieces")
    args = ap.parse_args()

    profiles, refused = _bach_profiles(args.corpus, args.db, args.slice, args.metre)
    reference = bands(profiles)
    lines = [f"slice {args.slice!r}, metre {args.metre} only ({len(profiles)} movements "
             f"profiled, {len(refused)} refused)"]
    lines += [f"    refused {r}" for r in refused]
    lines += band_lines(reference)
    if args.note:
        got = profile_rows(load_note(args.note).rows, _bar_len(args.metre))
        lines += ["", *profile_lines(os.path.basename(args.note), got)]
        if not isinstance(got, Unchecked):
            call = verdict(got, reference)
            lines.append(f"    verdict: {call.reason if isinstance(call, Unchecked) else
                                        ('OUT OF BAND: ' + ', '.join(call.out) if call.out
                                         else 'inside Bach on every comparable measure')}")
    if args.mutants:
        lines += mutant_lines(reference)
    sys.stdout.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
