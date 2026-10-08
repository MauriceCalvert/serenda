"""One of OUR 4/4 `.note` files read as a MOVEMENT, so the toccata study tools that read Bach off `canonical.db`
measure our output with the same rulers (docs/Tier3_Design/toccata/toccata_implement.md S1).

The tools read a movement as its sounding notes (onset tick, end of sounding, pitch) on its
bar grid (`MovementGrid`). A `.note` gives the same: offsets and WRITTEN values in whole notes, so a note sounds from
its offset for its value (Bach's `off` is the later of his MIDI gate and the inter-onset interval; ours has no gate,
and the written value is what the realiser holds). The grid is 4/4 from offset 0 (the tools' `.note` reads are 4/4
only, as `toccata_seq_study.read_note` is). The key areas are the corpus's own detector (`interpret_keyarea_detect.key_areas`,
the 5-bar profile window `tKeyArea` was built with) run over our notes and anchored to the home key as `tKeyArea`'s are,
so Bach's journey and ours are one reading.

`bars` cuts a window and renumbers it from bar 1 (the toccata's body inside a joined work). External data: every row
is checked, and a row the tools would misread is refused, naming the line.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from analysis.io.canonical_grid import MovementGrid
from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.interpret_keyarea import KeyArea, anchor_home
from corpus.tools.canonical.interpret_keyarea_detect import key_areas
from corpus.tools.canonical.quantise_rebar import build_metre_map

PPQ: int = 480                       # ticks a quarter: the ppq of every file of Bach's slice
_HEADER: str = "offset,midi,duration,track,bar,beat,pitch"
_FIELDS: int = 7
_BAR: Fraction = Fraction(1)         # a 4/4 bar in whole notes
_QUARTERS_PER_WHOLE: int = 4
_OCTAVE: int = 12


@dataclass(frozen=True)
class Row:
    """One `.note` row: offset and written value in whole notes, the MIDI pitch, its part (track) and its bar."""
    on: Fraction
    value: Fraction
    midi: int
    track: int
    bar: int


def read_rows(path: Path, *, bars: tuple[int, int] | None = None) -> list[Row]:
    """The rows of *path* in onset order (highest pitch first at an onset), *bars* (inclusive) renumbered from 1."""
    lines: list[str] = path.read_text(encoding="ascii").splitlines()
    assert lines and lines[0] == _HEADER, f"{path}: first line {lines[:1]} is not the .note header {_HEADER!r}"
    lo, hi = bars or (1, 10 ** 9)
    assert 1 <= lo <= hi, f"bars {bars}: expected 1 <= lo <= hi"
    out: list[Row] = []
    for number, line in enumerate(lines[1:], start=2):
        cells: list[str] = line.split(",")
        assert len(cells) == _FIELDS, f"{path}:{number}: {len(cells)} fields, expected {_FIELDS} ({_HEADER})"
        on, value, midi, track, bar = Fraction(cells[0]), Fraction(cells[2]), int(cells[1]), int(cells[3]), int(cells[4])
        assert on >= 0 and value > 0 and 0 <= midi <= 127 and track >= 0, f"{path}:{number}: row {line!r} out of range"
        assert bar == on // _BAR + 1, f"{path}:{number}: bar {bar} disagrees with offset {on} in 4/4 (4/4 only)"
        if lo <= bar <= hi:
            out.append(Row(on - (lo - 1) * _BAR, value, midi, track, bar - lo + 1))
    assert out, f"{path}: no notes in bars {lo}-{hi}"
    return sorted(out, key=lambda r: (r.on, -r.midi))


def _tick(whole: Fraction, ppq: int) -> int:
    """*whole* notes as ticks. A position off the grid is refused (a triplet written as a rounded decimal is one):
    loud, never rounded."""
    ticks: Fraction = whole * _QUARTERS_PER_WHOLE * ppq
    assert ticks.denominator == 1, f"{whole} whole notes is off the {ppq}-per-quarter tick grid"
    return int(ticks)


def sounding(rows: list[Row], *, ppq: int = PPQ) -> list[tuple[int, int, int]]:
    """The rows as sounding notes, `(onset tick, end of sounding tick, pitch)`: the end is onset + written value.
    Each tool builds its own note type from these (`toccata_fragments.Note(*t)`), so this module imports none."""
    return [(_tick(r.on, ppq), _tick(r.on + r.value, ppq), r.midi) for r in rows]


def grid(*, ppq: int = PPQ) -> MovementGrid:
    """A 4/4 bar grid from tick 0."""
    return MovementGrid(origin_tick=0, ppq=ppq, metre=build_metre_map(changes=((Fraction(0), 4, 4),)))


def areas(rows: list[Row], *, home: tuple[int, str, str]) -> list[KeyArea]:
    """The key areas of the rows by the corpus's own detector, anchored as `tKeyArea`'s are (`anchor_home`: the opening
    area takes the *home* key, `(tonic pitch class, mode, label)`, at a low confidence where the detector disagreed)."""
    return anchor_home(key_areas([DecoNote(note_id=i, actuator=r.track, midi=r.midi, offset=float(r.on), duration=float(r.value),
                               duration_doubt=0, bar=r.bar, beat=None, mel_interval=None, leap_or_step=None,
                               contour=None, mel_doubt=0, beat_strength=None, on_beat=None, degree=None,
                               inflection=None, pitch_class=r.midi % _OCTAVE)  # lawcheck: L028 a pitch-class wrap
                      for i, r in enumerate(rows)]), *home)
