"""Probe what Bach's BASS does under a build-up: does it hold one note, or re-strike it?

    python tools/research/probe_dominant_pedal.py --db <canonical.db>

The measurement finding #0465's operator ruling folds into its own session. The ruling is
"the bass holds one note through the entire build-up and the upper hand moves over it",
and it asks for the corpus fact behind the realisation: over the two-part inventions,
when the LOWER voice parks on one pitch, how long does the park last, is it ONE note or
several, and what does the upper voice do over it?

Definitions, all falsifiable from the notes alone, so nothing here depends on an analysis
the corpus does not carry:

- a PARK is a maximal run of consecutive lower-voice notes on one MIDI pitch. An octave
  alternation is not a park -- a pedal is one pitch, and `G2 G3 G2` is a figure;
- a park COUNTS when it spans at least one bar of the movement's own metre. Below that it
  is an ordinary repeated note, not a bass that stopped moving;
- a park is a PEDAL when the upper voice keeps moving over it. Both voices stopping
  together is a held final chord, a different thing, and it is reported apart;
- its FUNCTION is read off the movement's stated home key: `tonic`, `dominant` or `other`
  by the parked pitch class, which is the only key fact used;
- `notes` is how many attacks the park carries. `1` is a held note; more is a re-strike,
  and the attack rate says at what period.

Prints; writes nothing. `data/mined/` is a committed artefact tree with its own staging
and provenance, and this is one session's measurement against a slice whose staged
provenance no longer matches the rebuilt DB -- so it reports, and the numbers are quoted
into the finding, where the design that reads them lives.

A010: argv is read through `analysis.io.tool_args`; this file is under `tools/`, not
`src/`, so it keeps its own `main(argv)` and `__main__` guard like every mining tool.
"""
from __future__ import annotations

import sqlite3
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from analysis.io.corpus_key import StatedKey, stated_key
from analysis.io.movement_voices import (
    METRE_REFUSALS,
    mean_midi,
    metre_or_refusal,
    voice_rows,
)
from analysis.io.selection import Slice, select_movements
from analysis.io.tool_args import required_flag
from theory.metre import bar_length

_USAGE: str = "python tools/research/probe_dominant_pedal.py --db <canonical.db>"
# The two-part inventions: BWV 772-786, the slice this engine's invention genre models.
_FIRST_INVENTION: int = 772
_LAST_INVENTION: int = 786
# A park must stop the bass for a whole bar to be a bass that stopped moving.
_MIN_PARK_BARS: Fraction = Fraction(1)
# What the upper voice must be doing, per bar, for a park to be a PEDAL rather than a
# held chord: more attacks than the slowest figuration, so the line is audibly running.
_MOVING_UPPER_PER_BAR: float = 3.0
# Scale steps of the two functions a pedal carries, as semitone offsets from the tonic.
_TONIC_ST: int = 0
_DOMINANT_ST: int = 7


@dataclass(frozen=True)
class Park:
    """One maximal same-pitch run in the lower voice: where it sits, how long it holds,
    how many attacks it carries, and the rates that answer the question. `per_bar` rates
    are counts over bars, the unit the question is asked in -- a rate, not a sum of two
    quantities, which is why the division is justified rather than avoided."""
    work: str
    bar: int
    bars: float
    notes: int
    function: str
    attacks_per_bar: float
    upper_per_bar: float

    @property
    def is_pedal(self) -> bool:
        """The upper voice keeps moving over it -- a pedal, not a held final chord."""
        return self.upper_per_bar >= _MOVING_UPPER_PER_BAR


def _function(*, midi: int, tonic: int) -> str:
    """`tonic` / `dominant` / `other` for the parked pitch, off the stated home key."""
    step: int = (midi - tonic) % 12
    if step == _TONIC_ST:
        return "tonic"
    if step == _DOMINANT_ST:
        return "dominant"
    return "other"


def _runs(rows: list[tuple[Fraction, Fraction, int]]) -> list[tuple[int, int]]:
    """Maximal same-MIDI runs of *rows* as `(start index, note count)`, in order."""
    out: list[tuple[int, int]] = []
    start: int = 0
    for i in range(1, len(rows) + 1):
        if i < len(rows) and rows[i][2] == rows[start][2]:
            continue
        out.append((start, i - start))
        start = i
    return out


def _park(
    *,
    work: str,
    lower: list[tuple[Fraction, Fraction, int]],
    upper: list[tuple[Fraction, Fraction, int]],
    start: int,
    count: int,
    bar: Fraction,
    tonic: int,
) -> "Park | None":
    """One run as a Park, or None when it does not span `_MIN_PARK_BARS`."""
    onset: Fraction = lower[start][0]
    end: Fraction = lower[start + count - 1][0] + lower[start + count - 1][1]
    if end - onset < _MIN_PARK_BARS * bar:
        return None
    bars: float = float((end - onset) / bar)
    moving: int = sum(1 for off, _d, _m in upper if onset <= off < end)
    return Park(
        work=work, bar=int(onset / bar) + 1, bars=bars, notes=count,
        function=_function(midi=lower[start][2], tonic=tonic),
        attacks_per_bar=count / bars,  # lawcheck: L028 a RATE, attacks per bar
        upper_per_bar=moving / bars,  # lawcheck: L028 a RATE, upper notes per bar
    )


def _movements(conn: sqlite3.Connection) -> dict[int, str]:
    """`{movement id -> work label}` for the two-part inventions."""
    ids = select_movements(conn, Slice(
        name="inventions", catalog="BWV",
        numbers=tuple(range(_FIRST_INVENTION, _LAST_INVENTION + 1)),
        max_actuators=2,
    ))
    places: str = ",".join("?" * len(ids))
    return {
        int(mid): f"{cat} {num}"
        for mid, cat, num in conn.execute(
            f"SELECT ID, catalog, catalog_number FROM vMovement WHERE ID IN ({places})",
            list(ids))
    }


def probe(*, db: Path) -> tuple[list[Park], list[tuple[str, str]]]:
    """Every qualifying park over the slice, plus the movements counted out by name."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    parks: list[Park] = []
    skipped: list[tuple[str, str]] = []
    for movement, work in sorted(_movements(conn).items()):
        key: StatedKey | None = stated_key(conn, movement)
        metre = metre_or_refusal(conn, movement)
        voices = voice_rows(conn, movement)
        if key is None or isinstance(metre, str) or len(voices) != 2:
            assert metre in METRE_REFUSALS or not isinstance(metre, str), (
                f"{work}: unknown metre refusal {metre!r}")
            skipped.append((work, f"key={key} metre={metre} actuators={len(voices)}"))
            continue
        labels = sorted(voices, key=lambda label: mean_midi(voices[label]))
        parks += [
            p for start, count in _runs(voices[labels[0]])
            for p in [_park(
                work=work, lower=voices[labels[0]], upper=voices[labels[1]],
                start=start, count=count, bar=bar_length(metre=metre),
                tonic=key.tonic)]
            if p is not None
        ]
    conn.close()
    return parks, skipped


def _summary(*, parks: list[Park], function: str) -> str:
    """One function's held/re-struck split over the PEDALS, with its spans and rates."""
    rows: list[Park] = [p for p in parks if p.function == function and p.is_pedal]
    if not rows:
        return f"{function}: no pedal"
    held: int = sum(1 for p in rows if p.notes == 1)
    spans: list[float] = sorted(p.bars for p in rows)
    upper: list[float] = sorted(p.upper_per_bar for p in rows)
    return (
        f"{function}: {len(rows)} pedals, {held} held as ONE note, "
        f"{len(rows) - held} re-struck; bars min/median/max "
        f"{spans[0]:.2f}/{spans[len(spans) // 2]:.2f}/{spans[-1]:.2f}; "
        f"attacks per bar max {max(p.attacks_per_bar for p in rows):.2f}; "
        f"upper notes per bar median {upper[len(upper) // 2]:.2f}")


def _report(*, parks: list[Park], skipped: list[tuple[str, str]]) -> str:
    """The printed measurement: every park, then the held/re-struck split per function."""
    lines: list[str] = [
        f"parks (lower voice, one pitch, >= {_MIN_PARK_BARS} bar): {len(parks)}, of which "
        f"pedals (upper voice moving, >= {_MOVING_UPPER_PER_BAR} notes/bar): "
        f"{sum(1 for p in parks if p.is_pedal)}",
        f"movements counted out: {[f'{w}: {why}' for w, why in skipped]}",
        "",
        "work        bar  bars  notes  attacks/bar  function   upper/bar  pedal",
    ]
    lines += [
        f"{p.work:<11} {p.bar:>3}  {p.bars:>4.2f}  {p.notes:>5}  "
        f"{p.attacks_per_bar:>11.2f}  {p.function:<9}  {p.upper_per_bar:>8.2f}  "
        f"{'yes' if p.is_pedal else 'no'}"
        for p in sorted(parks, key=lambda q: (q.work, q.bar))
    ]
    return "\n".join(lines + [""] + [
        _summary(parks=parks, function=function)
        for function in ("dominant", "tonic", "other")])


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    parks, skipped = probe(db=Path(required_flag(argv, "--db", usage=_USAGE)))
    print(_report(parks=parks, skipped=skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
