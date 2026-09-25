"""Rung R6: run the engine's hard-fault checker over a slice of REAL corpus movements.

    python tools/analysis/corpus_check_cli.py --catalog BWV --work-genre invention

The ceiling of the Bach-vs-engine divergence study. See `analysis.proof.corpus_check` for
what is and is not checked -- notably that `unprepared_dissonance` can only be a WARNING
here, because D012 scopes it to cadence spans and a real movement carries none.

Faults are reported, never raised (D015). Exit status is 1 when any movement carries an ERROR
and 0 otherwise, so the run gates in a shell without the warnings, which inform rather than gate;
the error count is printed, never returned (a shell reads a status modulo 256, and argparse's
usage error is 2).
"""
from __future__ import annotations

import argparse
import os
import sqlite3
import sys
from collections import Counter

from analysis.io.barring import partition_barrable, barring_note
from analysis.io.canonical_grid import anacrusis
from analysis.io.selection import (
    Slice, add_slice_args, coverage_note, default_corpus, select_movements, slice_from_ns,
)
from analysis.proof.corpus_check import (
    check_movement, collapse_refusals, movement_metre_refusal, movement_notes, simultaneity_refusal,
)
from checker.piece_checker_faults import PieceFault


def _label(conn: sqlite3.Connection, movement_id: int) -> str:
    row = conn.execute(
        "SELECT catalog, catalog_number, ordinal FROM vMovement WHERE ID = :m",
        {"m": movement_id}).fetchone()
    return f"{row[0]} {row[1]}/{row[2]}" if row else f"movement {movement_id}"


def _report(conn: sqlite3.Connection, movement_id: int) -> tuple[int, Counter]:
    """One movement's line, returning its error count and its fault-kind tally."""
    notes, metre = movement_notes(conn, movement_id)
    faults: list[PieceFault] = check_movement(conn, movement_id)
    kinds: Counter = Counter(f"{f.kind}:{f.severity}" for f in faults)
    errors: int = sum(1 for f in faults if f.severity == "error")
    upbeat = anacrusis(conn, movement_id)
    print(f"  {_label(conn, movement_id):<12} mov={movement_id:<5} "
          f"{metre[0]}/{metre[1]:<4} notes={len(notes):<5} "
          f"errors={errors:<3} upbeat={str(upbeat):<5} "
          f"{' '.join(f'{k}={v}' for k, v in sorted(kinds.items())) or '-- clean --'}")
    for f in sorted((f for f in faults if f.severity == "error"),
                    key=lambda f: f.onset)[:8]:
        print(f"       ERROR {f.kind} at {f.onset} voices={f.voices}: {f.detail}")
    # An ornamental group the collapse declined to name is part of this movement the pass
    # did not speak for, so it is printed beside the count rather than left to be inferred
    # from a total that looks complete (#0235).
    for why in collapse_refusals(conn, movement_id):
        print(f"       UNCOLLAPSED {why}")
    return errors, kinds


def _expressible(conn: sqlite3.Connection, barrable: tuple[int, ...]) -> list[int]:
    """The barrable movements the checker can judge, each refusal printed by name. A double-stop
    (the note domain) and a metre the checker does not take are both refused here, never met by
    an assert that would end the run for every other movement (BWV 858, 12/16, did)."""
    refused: dict[int, str] = {m: simultaneity_refusal(conn, m) or movement_metre_refusal(conn, m)
                               for m in barrable}
    expressible: list[int] = [m for m in barrable if not refused[m]]
    print(f"R6 -- the engine's checker over {len(expressible)} REAL movements "
          f"({len(barrable) - len(expressible)} refused: the note domain or the "
          f"checker's metre cannot express them):")
    for movement_id, why in refused.items():
        if why:
            print(f"  {_label(conn, movement_id):<12} REFUSED -- {why}")
    return expressible


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", default=os.path.join(default_corpus(), "canonical.db"))
    add_slice_args(ap)
    ns = ap.parse_args(argv)
    sl: Slice = slice_from_ns(ns, name="r6")
    conn = sqlite3.connect(f"file:{ns.corpus}?mode=ro", uri=True)
    movements = select_movements(conn, sl)
    assert movements, (
        f"slice {sl.name!r} selected no movements from {ns.corpus}. Widen it, or check "
        f"the catalogue spelling -- nothing here infers a genre from a title.")
    note = coverage_note(conn, sl)
    if note:
        print(f"NOTE: {note}")
    barring = partition_barrable(conn, tuple(movements))
    if barring.unbarred:
        print(f"NOTE: {barring_note(barring, slice_name=sl.name)}")
    expressible: list[int] = _expressible(conn, barring.barrable)
    total: Counter = Counter()
    errors = 0
    for movement_id in expressible:
        movement_errors, kinds = _report(conn, movement_id)
        errors += movement_errors
        total.update(kinds)
    print(f"\nTOTAL errors={errors} over {len(expressible)} of "
          f"{len(barring.barrable)} movements")
    for kind, count in sorted(total.items()):
        print(f"  {kind:<32} {count}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
