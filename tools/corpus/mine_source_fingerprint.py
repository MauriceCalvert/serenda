# lawcheck: M008 a corpus build-and-calibrate tool: one read, one write, one calibration report
"""Build a SOURCE FINGERPRINT for the source-similarity gate (`checker.source_similarity`,
docs/Tier3_Design/chaconne/_readme.md S8.6), and re-prove the gate's run length on the source's own family.

Reads one movement of canonical.db, hashes every run of `--run` consecutive top-line tokens, and writes the hashes --
never a note -- to `--out`. Then the CALIBRATION: every other movement of the catalogue numbers `--family` names is
tokenised the same way and its longest run shared with the source is measured. The tool refuses to write unless every
such run is shorter than `--run`: the gate would otherwise refuse Bach's own idiom. The must-reject half is the gate's
test (`tests/source_similarity_test.py`).

    .venv\\Scripts\\python.exe tools\\corpus\\mine_source_fingerprint.py --db <main>\\corpus\\canonical.db
        --movement 21 --run 12 --family 1001-1012 --out data\\mined\\chaconne\\source_fingerprint.yaml
"""
from __future__ import annotations

import argparse
import sqlite3
from collections.abc import Sequence
from fractions import Fraction
from pathlib import Path

import yaml

from checker.source_similarity import Token, run_hashes, tokens


def _events(con: sqlite3.Connection, movement: int) -> list[tuple[Fraction, int]]:
    (ppq,) = con.execute("select ppq from vMovement where ID=?", (movement,)).fetchone()
    rows = con.execute("select onset_tick, midiNote from vNoteStrict where movement=? and junk_reason is null",
                       (movement,)).fetchall()
    assert rows, f"movement {movement} has no strict notes"
    return [(Fraction(t, ppq), p) for t, p in rows]


def _longest_shared(toks: Sequence[Token], source: Sequence[Token], ceiling: int) -> int:
    """The longest run of `toks` that `source` also sounds, up to `ceiling`."""
    longest = 0
    for n in range(1, ceiling + 1):
        held = set(run_hashes(toks=source, run=n))
        if not any(h in held for h in run_hashes(toks=toks, run=n)):
            break
        longest = n
    return longest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--movement", type=int, required=True)
    parser.add_argument("--run", type=int, required=True)
    parser.add_argument("--family", required=True, help="catalogue numbers lo-hi, e.g. 1001-1012")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    con = sqlite3.connect(args.db)
    source = tokens(events=_events(con, args.movement))
    lo, hi = (int(x) for x in args.family.split("-"))
    others = con.execute("select ID, catalog_number, ordinal from vMovement where cast(catalog_number as integer) "
                         "between ? and ? and ID != ? order by ID", (lo, hi, args.movement)).fetchall()
    shared = sorted(((_longest_shared(tokens(events=_events(con, mid)), source, args.run), f"{cat}/{ordinal}")
                     for mid, cat, ordinal in others), reverse=True)
    print(f"source movement {args.movement}: {len(source)} tokens; {len(others)} family movements")
    print("longest runs shared with the source:", shared[:8])
    assert shared and shared[0][0] < args.run, (
        f"movement {shared[0][1]} shares a run of {shared[0][0]} tokens with the source: a gate at {args.run} would "
        f"refuse the family's own idiom; raise --run past it")
    hashes = sorted(set(run_hashes(toks=source, run=args.run)))
    (title,) = con.execute("select catalog_number || '/' || ordinal || ' ' || movement_title from vMovement where ID=?",
                           (args.movement,)).fetchone()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(yaml.safe_dump({
        "run": args.run,
        "source": f"BWV {title} (canonical.db movement {args.movement}); calibrated on {len(others)} movements of "
                  f"BWV {args.family}, longest shared run {shared[0][0]} ({shared[0][1]})",
        "hashes": hashes}, sort_keys=False), encoding="utf-8")
    print(f"wrote {len(hashes)} run hashes to {args.out}")


if __name__ == "__main__":
    main()
