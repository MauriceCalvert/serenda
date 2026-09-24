"""A1's excursion mechanics (notation_output.md S3.3).

A note firmly beyond the dead-band on the wrong side of the divide opens a
candidate excursion; it COMMITS -- and migrates -- only when its sustained
span reaches `min_dwell` or a note would pile past `ledger_limit` ledger
lines at home. Otherwise the run is absorbed: ledger lines and stems do the
work, and a single passing note never flickers across the staves.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import NOTATION_MIN_RUN_NOTES, NOTATION_STAFF_LOWER, NOTATION_STAFF_UPPER

from output.pitch_letters import staff_step
from output.score_types import NotatedNote
from output.staff_geometry import default_clef, ledger_lines

# The engravable ledger ceiling under the BEST clef: the full keyboard
# compass fits within it (F1 = 4 below the bass, F6 = 3 above the treble).
# Beyond it an 8va would be required, which this idiom does not support (S9).
_LEDGER_ASSERT_MAX: int = 5

# A dead-band note may BRIDGE two firmly-far notes into one excursion only
# when it is brief -- a passing brush of the divide inside a sustained run.
# A longer hover is the line settling back toward home: candidacy ends.
_BRIDGE_MAX_DURATION: Fraction = Fraction(1, 8)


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


def staff_of_centre(centre: float, split: int, preference: str) -> int:
    """1 (upper) or 2 (lower) for a register centre against the split; the
    scoring register hint breaks an exact tie. The one divide both homes read:
    the realised median's (`home_staff`) and the planned one's
    (`staff_home_planned`)."""
    if centre > split:
        return NOTATION_STAFF_UPPER
    if centre < split:
        return NOTATION_STAFF_LOWER
    return NOTATION_STAFF_UPPER if preference == "high" else NOTATION_STAFF_LOWER


def home_staff(midis: list[int], split: int, preference: str) -> int:
    """1 (upper) or 2 (lower) from the voice's median register. A texture
    preset's voice takes its PLANNED home instead (`staff_home_planned`,
    prelude_voices.md S4.10); this is every other genre's."""
    ordered: list[int] = sorted(midis)
    return staff_of_centre(ordered[len(ordered) // 2], split, preference)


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
    """Committed excursions of one voice, over its sounding-note indices.

    The dwell trigger fires only for a PASSAGE -- min_dwell of time AND at
    least NOTATION_MIN_RUN_NOTES firmly-far notes; one sustained note a step
    past the divide is ledger-line writing, never a clef event (the bar-20
    half-note REJECT). A CANDIDATE run is sustained only by notes FIRMLY on
    the far side. A
    dead-band note stays on the current staff -- which, before commitment,
    is still HOME -- so ambiguity ends the candidacy rather than feeding it
    (the fix for the one-low-note-plus-hovering-tail false excursion: a
    single G3 followed by two bars around middle C is ledger-line treble
    writing, never a clef event). One bridging dead-band note is tolerated
    when the very next note is firmly far again (a dip inside a real
    excursion does not split it)."""
    home_dir: int = 1 if home == 1 else -1
    home_clef: str = default_clef(home)
    sides: dict[int, int] = {}
    for i in sounding:
        assert_engravable(notes[i])
        sides[i] = side_of(notes[i].midi, split, hysteresis)
    out: list[Excursion] = []
    run: list[int] = []
    for pos, i in enumerate(sounding + [None]):  # type: ignore[list-item]
        side: int | None = sides[i] if i is not None else None
        if not run:
            if side == -home_dir:
                run = [i]
            continue
        if side == -home_dir:
            run.append(i)
            continue
        bridges: bool = (
            side == 0
            and notes[i].duration <= _BRIDGE_MAX_DURATION
            and pos + 1 < len(sounding)
            and sides[sounding[pos + 1]] == -home_dir
        )
        if bridges:
            run.append(i)
            continue
        if _commits(notes, run, sides, home_dir, home_clef, min_dwell, ledger_limit):
            out.append(Excursion(first=run[0], last=run[-1]))
        run = []  # the line came back: home-side or settled in the dead band
    return out


def _commits(
    notes: tuple[NotatedNote, ...], run: list[int], sides: dict[int, int],
    home_dir: int, home_clef: str, min_dwell: Fraction, ledger_limit: int,
) -> bool:
    """Does a closed candidate run earn its migration? A sustained PASSAGE
    (min_dwell of time AND enough firmly-far notes) or piled ledgers."""
    first, last = notes[run[0]], notes[run[-1]]
    span: Fraction = last.onset + last.duration - first.onset
    far: list[int] = [j for j in run if sides[j] == -home_dir]
    piled: bool = any(
        ledger_lines(home_clef, staff_step(notes[j].letter, notes[j].octave))
        > ledger_limit
        for j in far
    )
    return piled or (span >= min_dwell and len(far) >= NOTATION_MIN_RUN_NOTES)
