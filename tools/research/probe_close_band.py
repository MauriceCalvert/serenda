# lawcheck: M008 analysis tool
"""probe_close_band -- does Bach's close stay inside the body's register at BOTH ends AT ONCE?

    .venv\\Scripts\\python.exe tools\\research\\probe_close_band.py --db corpus\\canonical.db [--slice invention]

`probe_close_floor.py` asks #0417's two questions one VOICE at a time: `--voice lower` gives
`under_floor` (the close below the body's floor, max +7 over 10 of 76) and `--voice upper` gives
`over_ceiling` (the close above the body's ceiling, max +4 over 1 of 77). Both are MARGINALS, and
#0417's own root sentence is that a marginal cannot reproduce a joint fact.

The joint fact is what a two-sided seat needs, because a retrieved final is shifted by WHOLE
OCTAVES as one rigid body: its floor and its ceiling cannot be chosen separately. So the design
question is not "how far under" and "how far over" but:

  * **both_ok** -- does ONE close satisfy `under_floor <= 7` and `over_ceiling <= 4` at the same
    time? If Bach routinely breaks one to keep the other, the two bounds are in competition and
    something must decide which yields.
  * **which he breaks** -- of the movements that break either bound, how many break the FLOOR and
    how many the CEILING. That is the corpus's own answer to "which side yields", and it is a
    measurement rather than a preference.
  * **slack** -- `(body's ceiling - body's floor) + 11` minus `(close's highest - close's lowest)`,
    both voices pooled. 11 is the two tolerances summed (7 under + 4 over), so this is exactly how
    much room a rigid whole-octave body has to be seated inside the joint bound. NEGATIVE means no
    seat can satisfy both no matter where it is put -- the gesture is wider than the body it must
    close, and the fault is the DRAW, not the seat. A rigid body needs 11 or more to be GUARANTEED
    a multiple-of-12 seat; between 0 and 11 it depends where the gesture happens to fall.

The close window is `probe_close_floor.py`'s, unchanged and from the same authority
(`mine_register_harmony.close_bars` / `final_cadence`), so the three tools cannot drift. A
movement whose EITHER voice is silent on either side of the seam states no joint band and is
excluded and counted -- which is why n here is at most the smaller of the two marginal runs.

Reports only; writes no artefact. A005: deterministic, no RNG. A010: argv parsed here, outside
`src/`, and it throws rather than degrading (L021).
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import median

from analysis.io.barring import partition_barrable

from mine_register_common import MovementRef, Row, TwoVoice, open_ro, strict_two_voice, two_voice
from mine_register_harmony import close_bars, final_cadence, grid_of

_DEFAULT_DB: str = "corpus/canonical.db"

# Bach's own two tolerances, from `probe_close_floor.py` over the strict-2-voice slice: the close
# goes under the body's floor in 10 movements of 76 and then by at most 7 semitones, and over the
# body's ceiling in 1 of 77 and then by 4. They are the bounds this probe reads jointly.
_UNDER_FLOOR_MAX: int = 7
_OVER_CEILING_MAX: int = 4


@dataclass(frozen=True)
class CloseBand:
    """One movement's close read against the body's register at BOTH ends at once."""

    ref: MovementRef
    under_floor: int      # body's lowest minus the close's lowest; positive = below the floor
    over_ceiling: int     # close's highest minus the body's highest; positive = above the ceiling
    slack: int            # (body span + the two tolerances) - close span; negative = unseatable


def _split(*, rows: list[Row], first: int, window: set[int]) -> tuple[list[Row], list[Row]]:
    """(body, close) for one voice: everything before the close's first bar, and the window."""
    return [r for r in rows if r.bar < first], [r for r in rows if r.bar in window]


def _measure(conn, ref: MovementRef) -> CloseBand | None:
    """This movement's joint row, or None where either voice states no close on either side."""
    fc = final_cadence(conn, ref.movement_id)
    if fc is None:
        return None
    window: set[int] = close_bars(conn, ref.movement_id, grid_of(conn, ref.movement_id))
    if not window:
        return None                      # a zero-length run is not a close (mine_close_shape r3)
    window = window | {fc[0]}
    first: int = min(window)
    pair: TwoVoice = two_voice(conn, ref.movement_id)
    lo_body, lo_close = _split(rows=pair.lower, first=first, window=window)
    hi_body, hi_close = _split(rows=pair.upper, first=first, window=window)
    if not (lo_body and lo_close and hi_body and hi_close):
        return None                      # a voice silent on one side states no band
    body_lo: int = min(r.midi for r in lo_body + hi_body)
    body_hi: int = max(r.midi for r in lo_body + hi_body)
    close_lo: int = min(r.midi for r in lo_close + hi_close)
    close_hi: int = max(r.midi for r in lo_close + hi_close)
    return CloseBand(
        ref=ref,
        under_floor=min(r.midi for r in lo_body) - min(r.midi for r in lo_close),
        over_ceiling=max(r.midi for r in hi_close) - max(r.midi for r in hi_body),
        slack=(body_hi - body_lo) + _UNDER_FLOOR_MAX + _OVER_CEILING_MAX - (close_hi - close_lo))


def _report(rows: list[CloseBand], *, label: str, skipped: int) -> None:
    """The joint compliance count, which bound he breaks when he breaks one, and the slack."""
    assert rows, f"{label}: no movement yielded a close measurable on both voices"
    floor_bad = [r for r in rows if r.under_floor > _UNDER_FLOOR_MAX]
    ceil_bad = [r for r in rows if r.over_ceiling > _OVER_CEILING_MAX]
    both_bad = [r for r in rows if r in floor_bad and r in ceil_bad]
    slack = sorted(r.slack for r in rows)
    sys.stdout.write(f"\n{label}: n = {len(rows)} measurable on BOTH voices, {skipped} excluded\n")
    sys.stdout.write(
        f"  both_ok (under_floor <= {_UNDER_FLOOR_MAX} AND over_ceiling <= {_OVER_CEILING_MAX}):"
        f" {len(rows) - len(floor_bad) - len(ceil_bad) + len(both_bad)}/{len(rows)}\n")
    sys.stdout.write(
        f"  breaks the FLOOR only {len(floor_bad) - len(both_bad)},"
        f" the CEILING only {len(ceil_bad) - len(both_bad)},"
        f" BOTH {len(both_bad)}\n")
    sys.stdout.write(
        f"  under_floor  median {median([r.under_floor for r in rows]):+.1f}"
        f" max {max(r.under_floor for r in rows):+d}\n")
    sys.stdout.write(
        f"  over_ceiling median {median([r.over_ceiling for r in rows]):+.1f}"
        f" max {max(r.over_ceiling for r in rows):+d}\n")
    sys.stdout.write(
        f"  slack (room for a rigid whole-octave seat) median {median(slack):+.1f}"
        f" min {slack[0]:+d} max {slack[-1]:+d}"
        f"  -- negative in {sum(1 for s in slack if s < 0)}/{len(slack)},"
        f" under 11 in {sum(1 for s in slack if s < 12)}/{len(slack)}\n")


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
    rows: list[CloseBand] = []
    skipped: int = 0
    for ref in [r for r in refs if r.movement_id in barrable]:
        row = _measure(conn, ref)
        if row is None:
            skipped += 1
            continue
        rows.append(row)
    _report(rows, label=name or "strict-2-voice corpus", skipped=skipped)
    for row in sorted(rows, key=lambda r: r.slack)[:8]:
        sys.stdout.write(
            f"    {row.ref.work} #{row.ref.ordinal} {row.ref.title[:26]:26s}"
            f" slack {row.slack:+3d}  under_floor {row.under_floor:+3d}"
            f"  over_ceiling {row.over_ceiling:+3d}\n")
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
