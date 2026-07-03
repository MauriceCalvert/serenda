"""A1's excursion mechanics (notation_output.md S3.3).

A note firmly beyond the dead-band on the wrong side of the divide opens a
candidate excursion; it COMMITS -- and migrates -- only when its sustained
span reaches `min_dwell` or a note would pile past `ledger_limit` ledger
lines at home. Otherwise the run is absorbed: ledger lines and stems do the
work, and a single passing note never flickers across the staves.
"""

from dataclasses import dataclass
from fractions import Fraction

from output.pitch_letters import staff_step
from output.score_types import NotatedNote
from output.staff_geometry import default_clef, ledger_lines

# The engravable ledger ceiling under the BEST clef: the full keyboard
# compass fits within it (F1 = 4 below the bass, F6 = 3 above the treble).
# Beyond it an 8va would be required, which this idiom does not support (S9).
_LEDGER_ASSERT_MAX: int = 5


@dataclass(frozen=True)
class Excursion:
    """A committed migration: sounding-note indices [first, last] (stream)."""
    first: int
    last:  int


def side_of(midi: int, split: int, hysteresis: int) -> int:
    """+1 firmly above the divide, -1 firmly below, 0 in the dead-band."""
    if midi > split + hysteresis:
        return 1
    if midi < split - hysteresis:
        return -1
    return 0


def home_staff(midis: list[int], split: int, preference: str) -> int:
    """1 (upper) or 2 (lower) from the voice's median register; the scoring
    register hint breaks an exact tie."""
    ordered: list[int] = sorted(midis)
    median: int = ordered[len(ordered) // 2]
    if median > split:
        return 1
    if median < split:
        return 2
    return 1 if preference == "high" else 2


def assert_engravable(note: NotatedNote) -> None:
    step: int = staff_step(note.letter, note.octave)
    best: int = min(ledger_lines("treble", step), ledger_lines("bass", step))
    assert best <= _LEDGER_ASSERT_MAX, (
        f"note at onset {note.onset} (voice {note.voice}, midi {note.midi}) "
        f"needs {best} ledger lines under its best clef -- 8va would be "
        f"required but is unsupported; the register is out of the keyboard's "
        f"engravable range (S9)"
    )


def committed_excursions(
    *,
    notes: tuple[NotatedNote, ...],
    sounding: list[int],
    home: int,
    split: int,
    hysteresis: int,
    min_dwell: Fraction,
    ledger_limit: int,
) -> list[Excursion]:
    """Committed excursions of one voice, over its sounding-note indices."""
    home_dir: int = 1 if home == 1 else -1
    home_clef: str = default_clef(home)
    out: list[Excursion] = []
    run: list[int] = []
    for i in sounding + [None]:  # type: ignore[list-item]
        n: NotatedNote | None = notes[i] if i is not None else None
        if n is not None:
            assert_engravable(n)
        side: int | None = (
            side_of(n.midi, split, hysteresis) if n is not None else None
        )
        if not run:
            if side == -home_dir:
                run = [i]
            continue
        if side is not None and side != home_dir:
            run.append(i)
            continue
        first, last = notes[run[0]], notes[run[-1]]
        span: Fraction = last.onset + last.duration - first.onset
        piled: bool = any(
            ledger_lines(home_clef, staff_step(notes[j].letter, notes[j].octave))
            > ledger_limit
            for j in run
            if side_of(notes[j].midi, split, hysteresis) == -home_dir
        )
        if span >= min_dwell or piled:
            out.append(Excursion(first=run[0], last=run[-1]))
        run = []  # the line returned home (only home-side notes close a run)
    return out
