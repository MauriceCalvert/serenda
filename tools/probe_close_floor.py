# lawcheck: M008 analysis tool
"""probe_close_floor -- does Bach's two-voice BASS speak below the floor its body held? (#0417)

    .venv\\Scripts\\python.exe tools\\probe_close_floor.py --db corpus\\canonical.db [--slice invention]

#0417 says the generated final close drops the bass up to 22 semitones into its first note, and
its 2026-09-21 section adds blind Bob on invention C/1009: the close reaches "sixteen semitones
below the floor this piece maintained for thirty-six bars". Both are claims ABOUT BACH that
nobody had measured, and the finding's own fix sketch opens "Measure first". This is that
measurement, and it is deliberately the corpus's own two questions, not a third:

  * **under_floor** -- (the body's lowest LOWER-voice note) minus (the close's lowest). Positive
    means the close speaks below a floor the body never broke; that is Bob's claim, exactly.
  * **seam_step** -- the signed adjacent interval in the lower voice from its last BODY note into
    its first CLOSE note. Negative is a drop. That is the finding's own "-22 semitones into its
    first note", exactly.

The close window is the CORPUS's, never an authored bar count: the terminal run of non-tonic bars
before the final cadence bar, plus that bar (`mine_register_harmony.close_bars` / `final_cadence`
-- the same rule `mine_close_shape` and the register frame use, so the three cannot drift). A
movement with no known final cadence, or a zero-length run (it never left home, so there is no
close to measure -- `mine_close_shape` rule 3), is excluded and counted.

For scale, `deepest_body_drop` reports the largest downward adjacent step the lower voice takes
INSIDE the body, so a close drop is read against what the same piece does elsewhere rather than
against nothing.

Reports only; writes no artefact. A005: deterministic, no RNG. A010: argv parsed here, outside
`src/`, and it throws rather than degrading (L021).
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import median

from analysis.io.barring import partition_barrable

from mine_register_common import (MovementRef, open_ro, quantiles, strict_two_voice,
                                  two_voice)
from mine_register_harmony import close_bars, final_cadence, grid_of

_DEFAULT_DB: str = "corpus/canonical.db"


@dataclass(frozen=True)
class CloseFloor:
    """One movement's two numbers, plus the body scale they are read against."""

    ref: MovementRef
    under_floor: int          # body's lowest lower-voice note minus the close's lowest
    seam_step: int            # signed semitones, last body note -> first close note
    deepest_body_drop: int    # largest downward adjacent step inside the body (negative)
    close_bars_n: int


def _measure(conn, ref: MovementRef) -> CloseFloor | None:
    """This movement's close-floor row, or None when the corpus states no close to measure."""
    fc = final_cadence(conn, ref.movement_id)
    if fc is None:
        return None
    window: set[int] = close_bars(conn, ref.movement_id, grid_of(conn, ref.movement_id))
    if not window:
        return None                      # a zero-length run is not a close (mine_close_shape r3)
    window = window | {fc[0]}
    first: int = min(window)
    lower = two_voice(conn, ref.movement_id).lower
    body = [r for r in lower if r.bar < first]
    close = [r for r in lower if r.bar in window]
    if not body or not close:
        return None                      # a voice silent through one side states no interval
    steps: list[int] = [b.midi - a.midi for a, b in zip(body, body[1:])]
    return CloseFloor(
        ref=ref,
        under_floor=min(r.midi for r in body) - min(r.midi for r in close),
        seam_step=close[0].midi - body[-1].midi,
        deepest_body_drop=min(steps) if steps else 0,
        close_bars_n=len(window))


def _report(rows: list[CloseFloor], *, label: str, skipped: int) -> None:
    """Print the two distributions, and how often each claim's sign actually holds."""
    assert rows, f"{label}: no movement yielded a close to measure"
    under: list[int] = sorted(r.under_floor for r in rows)
    seam: list[int] = sorted(r.seam_step for r in rows)
    deep: list[int] = sorted(r.deepest_body_drop for r in rows)
    sys.stdout.write(f"\n{label}: n = {len(rows)} measured, {skipped} with no close to measure\n")
    sys.stdout.write(
        f"  under_floor (close BELOW the body's floor, semitones):"
        f" p10 {quantiles(under, [0.10])[0]:.1f}"
        f" median {median(under):.1f}"
        f" p90 {quantiles(under, [0.90])[0]:.1f}"
        f" max {under[-1]}"
        f"  -- goes under at all in {sum(1 for u in under if u > 0)}/{len(under)}\n")
    sys.stdout.write(
        f"  seam_step (last body note -> first close note, signed):"
        f" p10 {quantiles(seam, [0.10])[0]:.1f}"
        f" median {median(seam):.1f}"
        f" p90 {quantiles(seam, [0.90])[0]:.1f}"
        f" min {seam[0]}"
        f"  -- drops >= an octave in {sum(1 for s in seam if s <= -12)}/{len(seam)}\n")
    sys.stdout.write(
        f"  deepest_body_drop (the same voice, inside the body):"
        f" median {median(deep):.1f} min {deep[0]}\n")


def _slice_of(refs: list[MovementRef], *, name: str) -> list[MovementRef]:
    """The named genre's members, or every member when no slice is named."""
    if not name:
        return refs
    out = [r for r in refs if r.effective_genre == name]
    assert out, f"no strict-2-voice movement carries genre {name!r}"
    return out


def main(argv: list[str]) -> int:
    """Measure and report; 0 always (a refusal throws, L021)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    name: str = argv[argv.index("--slice") + 1] if "--slice" in argv else ""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = open_ro(db)
    refs = _slice_of(strict_two_voice(conn), name=name)
    barrable = set(partition_barrable(conn, tuple(r.movement_id for r in refs)).barrable)
    rows: list[CloseFloor] = []
    skipped: int = 0
    for ref in [r for r in refs if r.movement_id in barrable]:
        row = _measure(conn, ref)
        if row is None:
            skipped += 1
            continue
        rows.append(row)
    _report(rows, label=name or "strict-2-voice corpus", skipped=skipped)
    for row in sorted(rows, key=lambda r: r.under_floor, reverse=True)[:8]:
        sys.stdout.write(
            f"    {row.ref.work} #{row.ref.ordinal} {row.ref.title[:28]:28s}"
            f" under {row.under_floor:+3d}  seam {row.seam_step:+3d}"
            f"  body drop {row.deepest_body_drop:+3d}  close {row.close_bars_n} bars\n")
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
