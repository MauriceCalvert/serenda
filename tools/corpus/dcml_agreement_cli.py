# lawcheck: M008 measurement report, one flat function per report section
r"""Measure `canonical.db`'s derived harmony, keys and cadences against a DCML expert-annotated corpus.

    tools\corpus\dcml_agreement.cmd --dcml <DCML corpus root> [--corpus <dir>] [--db canonical.db]
        [--floor 0.8] [--keys stored|inferred]

The DCML corpora (github.com/DCMLab/dcml_corpora; first measured: `bach_en_fr_suites`, BWV 806-817,
CC BY-NC-SA 4.0, kept OUTSIDE the repository like the solo-strings comparator) label every chord,
local key and cadence of an edited score by hand, under a published standard, with a reviewer.
Our tonal layers (`tHarmony`, `tKeyArea`, `tCadence`) are inferred from MIDI and have never been
checked against a human reading. This is that check.

Each DCML movement is paired with the PREFERRED movement of the same BWV number whose notes it fits
best (`dcml_align`): pairing by ordinal is wrong in the measured corpus (BWV 812 and 814 hold
`Menuet I and II` as one movement; BWV 814's fourth movement is an Anglaise in ours, a Gavotte in
DCML's). A pair that places under `--floor` of the score's sounding measures on our axis is
UNALIGNED and reported, never measured. An aligned movement with no usable metre carries no
derived layer (the withholding cascade) and is reported as WITHHELD.

A DCML movement names its work: `BWV806_01_Prelude` (catalogue BWV) or `K001` (catalogue K,
Scarlatti, read against `scarlatti.db`). `--keys inferred` measures the key-area DETECTOR on our
notes instead of the stored `tKeyArea` -- the S4 benchmark (dcml_programme.md), since a movement
whose areas are transcribed from these very labels agrees with them by construction.

READ-ONLY on both sides. A measurement, not a gate: exit 0 whatever it finds.
"""
from __future__ import annotations

import argparse
import os
import re
import sqlite3
from collections import Counter
from pathlib import Path

from analysis.io.selection import default_corpus
from dcml_agreement import (CONFIDENCE_BANDS, cadence_pairs, chord_tally, key_tally)
from dcml_align import Alignment, align
from dcml_movement_read import DcmlMovement, read_movement
from dcml_ours_read import OurMovement, open_corpus, preferred_movements, with_inferred_keys

_NAME = re.compile(r"(?P<catalog>BWV|K)(?P<number>\d{3,4})(?:_\d{2}a?_\S+)?")
_KEY_CLASSES = ("same", "parallel", "relative", "fifth", "other", "none")


def main() -> None:
    args = _parse()
    root = Path(args.dcml)
    names = sorted(p.name.removesuffix(".harmonies.tsv")
                   for p in (root / "harmonies").glob("*.harmonies.tsv"))
    assert names, f"no harmonies/*.harmonies.tsv under {root}: --dcml must be the corpus root"
    conn = open_corpus(_db_path(args))
    chords: Counter[str] = Counter()
    keys: Counter[str] = Counter()
    cadences: dict[str, list] = {"matched": [], "missed": [], "extra": []}
    status: Counter[str] = Counter()
    print(f"{'DCML movement':<40} {'ours':<34} {'placed':>6} {'recall':>6}  "
          f"{'root':>5} {'cover':>5} {'key':>5}  cad")
    for name in names:
        dcml = read_movement(root, name)
        ours, al = _pair(conn, dcml)
        if ours is not None and args.keys == "inferred":
            ours = with_inferred_keys(conn, ours)
        verdict = _verdict(ours, al, args.floor)
        status[verdict] += 1
        if verdict != "measured":
            print(f"{name:<40} {_label(ours):<34} {verdict.upper()}"
                  + (f"  placed {al.placed_share:.2f} recall {al.recall:.2f}" if al else ""))
            continue
        chord, key = chord_tally(dcml, al, ours), key_tally(dcml, al, ours)
        matched, missed, extra = cadence_pairs(dcml, al, ours)
        chords += chord
        keys += key
        cadences["matched"] += matched
        cadences["missed"] += missed
        cadences["extra"] += extra
        print(f"{name:<40} {_label(ours):<34} {al.placed_share:>6.2f} "
              f"{al.recall:>6.2f}  {_pct(chord['root'], chord['covered']):>5} "
              f"{_pct(chord['covered'], chord['total']):>5} {_pct(key['same'], key['total']):>5}  "
              f"{len(matched)}/{len(matched) + len(missed)} (+{len(extra)})")
    _summary(status, chords, keys, cadences)


def _parse() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dcml", required=True, help="the DCML corpus root (holds harmonies/, notes/)")
    ap.add_argument("--corpus", default=default_corpus(), help="dir holding canonical.db")
    ap.add_argument("--db", default="canonical.db")
    ap.add_argument("--floor", type=float, default=0.8,
                    help="least share of the score's measures placed for a pair to be measured")
    ap.add_argument("--keys", choices=("stored", "inferred"), default="stored",
                    help="key areas from tKeyArea, or re-read by the detector (the S4 benchmark)")
    return ap.parse_args()


def _db_path(args: argparse.Namespace) -> str:
    path = os.path.join(args.corpus, args.db)
    assert os.path.isfile(path), (
        f"corpus not found: {path!r}. The DBs are gitignored and live in the main checkout only, "
        f"so from a worktree set SERENDA_CORPUS or pass --corpus.")
    return path


def _pair(conn: sqlite3.Connection,
          dcml: DcmlMovement) -> tuple[OurMovement | None, Alignment | None]:
    """Our preferred movement of the same work that the score fits best, and that fit."""
    match = _NAME.fullmatch(dcml.name)
    assert match, (f"DCML movement {dcml.name!r} follows neither BWVnnn_NN[a]_Title nor Knnn "
                   f"naming")
    candidates = [m for m in _work(conn, match["catalog"], str(int(match["number"]))) if m.notes]
    fits = [(align(dcml, m.notes), m) for m in candidates]
    if not fits:
        return None, None
    al, ours = max(fits, key=lambda fit: fit[0].placed_share * fit[0].recall)
    return ours, al


_WORKS: dict[tuple[str, str], list[OurMovement]] = {}


def _work(conn: sqlite3.Connection, catalog: str, number: str) -> list[OurMovement]:
    if (catalog, number) not in _WORKS:
        _WORKS[catalog, number] = preferred_movements(conn, catalog, number)
    return _WORKS[catalog, number]


def _verdict(ours: OurMovement | None, al: Alignment | None, floor: float) -> str:
    if ours is None or al is None:
        return "absent"
    if al.placed_share < floor:
        return "unaligned"
    if not ours.spans:
        return "withheld"
    return "measured"


def _label(ours: OurMovement | None) -> str:
    return "-" if ours is None else f"{ours.movement} {ours.ordinal}.{ours.title}"[:34]


def _pct(part: float, whole: float) -> str:
    return f"{100 * part / whole:.0f}%" if whole else "-"


def _summary(status: Counter[str], chords: Counter[str], keys: Counter[str],
             cadences: dict[str, list]) -> None:
    print("\nMOVEMENTS  " + "  ".join(f"{k} {v}" for k, v in sorted(status.items())))
    print(f"\nCHORDS (duration-weighted, measured movements)  label time {chords['total']:.1f} wn")
    print(f"  covered by a tHarmony span   {_pct(chords['covered'], chords['total'])}")
    for stat in ("root", "root+triad", "root+quality", "bass"):
        print(f"  {stat:<28} {_pct(chords[stat], chords['covered'])} of covered")
    for band, _edge in CONFIDENCE_BANDS:
        print(f"  root, confidence {band:<10}  {_pct(chords['root' + band], chords['covered' + band])}"
              f"  ({_pct(chords['covered' + band], chords['covered'])} of covered)")
    print(f"\nKEYS (duration-weighted)")
    for kind in _KEY_CLASSES:
        share = 100 * keys[kind] / keys["total"] if keys["total"] else 0.0
        print(f"  {kind:<10} {share:5.1f}%")
    for side in ("home", "away"):
        whole = keys[side + "_total"]
        share = 100 * keys[side + "_same"] / whole if whole else 0.0
        print(f"  same, experts' {side} stretches  {share:5.1f}%  "
              f"({_pct(whole, keys['total'])} of labelled time)")
    _cadence_summary(cadences)


def _cadence_summary(cadences: dict[str, list]) -> None:
    found = Counter(kind for kind, _ours in cadences["matched"])
    missed = Counter(cadences["missed"])
    print("\nCADENCES (DCML type: found within half a bar / total; our type when found)")
    for kind in sorted(set(found) | set(missed)):
        ours = Counter(o for k, o in cadences["matched"] if k == kind)
        print(f"  {kind:<4} {found[kind]:>4}/{found[kind] + missed[kind]:<4} "
              f"{_pct(found[kind], found[kind] + missed[kind]):>5}   as "
              + ", ".join(f"{o} {n}" for o, n in ours.most_common()))
    total_ours = len(cadences["matched"]) + len(cadences["extra"])
    print(f"  ours with no DCML cadence within half a bar: {len(cadences['extra'])}/{total_ours}"
          f"  ({Counter(cadences['extra']).most_common()})")


if __name__ == "__main__":
    main()
