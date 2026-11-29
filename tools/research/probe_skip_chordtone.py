# lawcheck: M008 an analysis/reporting CLI -- it reads BOTH populations (Bach's corpus
# spans and our composed slots) through ONE classifier on purpose; splitting it at a
# statement count would put the two halves' classifiers in two files and the comparison
# this probe exists to make would stop being like-for-like
"""Is a note reached AND left by a SKIP a chord tone? Bach's preludes against ours (#0404).

    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_skip_chordtone.py --bach [--db <path>]
    PYTHONPATH=. .venv/Scripts/python.exe tools/research/probe_skip_chordtone.py <genre> <key> <seed>...

#0404's first measurement of 2026-09-21 moved the root out of the quality draw and onto the
figure, and proposed a mechanism: the upper figure opens on the THIRD and walks the drawn cell
literally, so a cell of skips spells 3-5-7 over a root bass. This asks the question that tests
it, on BOTH sides with the same classifier: of the notes a line LEAPS INTO and LEAPS OUT OF,
how many are chord tones of the harmony they sound under?

The answer, recorded so the next reader does not re-derive it: Bach 15662/16585 (0.944) against
15799/23312 (0.678) for step-in/step-out -- the passing-tone rule, measured. And the proposed
mechanism is REFUTED: of 68 skip-bounded notes that are off the chord over `praeludium`
C/1-3, NONE is a seventh above the slot root. The heard seventh is a step-approached note, the
one class Bach himself leaves off the chord.

The classifier is the corpus's own -- `tNoteDeco.leap_or_step`, step iff |interval| <= 2
semitones -- and our side re-derives it from a fresh interval because a composed note carries
no decoration. A `mel_doubt` at either end ABSTAINS (the corpus says that successor is not a
melodic one), so the denominators are decided notes, never all of them.

Bach's harmony is the `tHarmony` span the note's onset falls in; ours is the `HarmonicSlot`
from `result.plan.harmonic_grid`, read from the plan and never from the trace or the engraved
chord band (both are prose). Our side also names, per cell of the 2x2, how many of its
non-chord tones are the SEVENTH above the slot's root, with the whole histogram of semitones
above it beside them -- Bob's sentence, counted rather than assumed.

The BLAS caps are the runbook's (section 0): uncapped, the worker pool emits garbage pieces.
"""
import sqlite3
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from analysis.harmony.harmony_rungs import predecessors
from common.constants import LEAP_OR_STEP_SEMITONES
from analysis.io.mined_slice import slice_movements
from common.domain_harmony import HarmonicSlot
from common.domain_note import Note
from corpus.tools.canonical.decorate_read import DecoNote, read_movement
from corpus.tools.canonical.interpret_chords import chord_pcs
from driver import compose

_DEFAULT_DB: str = "corpus/canonical.db"
_SLICE: str = "preludes"
_UPPER_VOICE: int = 0
# The corpus's own cut (decorate_line: step iff |interval| <= 2 semitones), repeated here
# for the composed side alone, which has no decoration to read.
_STEP_SEMITONES: int = LEAP_OR_STEP_SEMITONES
# Offsets are floats rounded to 6 dp upstream, so a span edge needs a tolerance.
_EPS: float = 1e-9
_SEVENTHS: frozenset[int] = frozenset({10, 11})
_CLASSES: tuple[str, ...] = ("leap->leap", "leap->step", "step->leap", "step->step")
_SPAN_QUERY: str = (
    "SELECT onset, span, root_pc, quality FROM tHarmony WHERE movement = ? ORDER BY onset")


def _class_name(*, into: str, out_of: str) -> str:
    """The 2x2 cell a note falls in, as `<into>-><out of>`."""
    return f"{into}->{out_of}"


def returns_same_pitch_class(semitones: "int | None") -> bool:
    """True iff this melodic move lands on the SAME pitch class -- a whole number of octaves.

    An octave displacement is not a skip to a new harmonic place; it is the same note, higher or
    lower. #0404's screen is maximised by it -- a figure built of octave snaps keeps every
    leap-bounded note on whatever chord tone it started from, so it states its chord trivially and
    always, while a real arpeggio fails on any passing tone it leaps into (operator ruling
    2026-09-22: do not count an octave as a leap for that test, and re-measure Bach the same way).
    """
    return (semitones is not None and semitones != 0
            and semitones % 12 == 0)  # lawcheck: L028 semitones folded by the octave


def _deco_class(*, into: "DecoNote | None", out_of: DecoNote,
                octave_blind: bool = False) -> "str | None":
    """One Bach note's cell, or None where the corpus abstains (a line end, a doubted
    melodic successor at either end)."""
    if octave_blind and (returns_same_pitch_class(into.mel_interval if into else None)
                         or returns_same_pitch_class(out_of.mel_interval)):
        return None
    if into is None or into.leap_or_step is None or out_of.leap_or_step is None:
        return None
    if into.mel_doubt or out_of.mel_doubt:
        return None
    return _class_name(into=into.leap_or_step, out_of=out_of.leap_or_step)


def _step_or_leap(semitones: int) -> str:
    """The composed side's own cut, on the corpus's threshold."""
    return "step" if abs(semitones) <= _STEP_SEMITONES else "leap"


def bach_tallies(*, db: Path, octave_blind: bool = False) -> dict[str, Counter]:
    """Per cell of the 2x2: how many of the slice's notes are chord tones of their span."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    works = slice_movements(conn=conn, db=str(db), slice_name=_SLICE)
    out: dict[str, Counter] = defaultdict(Counter)
    for movement in sorted(works):
        notes = read_movement(conn, movement, policy="flagged")
        before = predecessors(notes)
        spans = conn.execute(_SPAN_QUERY, (movement,)).fetchall()
        starts: list[float] = [float(row[0]) for row in spans]
        for note in notes:
            index: int = bisect_right(starts, note.offset + _EPS) - 1
            if index < 0:
                continue
            onset, span, root_pc, quality = spans[index]
            if note.offset >= float(onset) + float(span) - _EPS:
                continue
            cell = _deco_class(into=before[note.note_id], out_of=note,
                               octave_blind=octave_blind)
            if cell is None:
                continue
            out[cell][note.pitch_class in chord_pcs(int(root_pc), str(quality))] += 1
    conn.close()
    assert out, f"{db}: slice {_SLICE!r} yielded no decided note"
    return out


def _slot_at(*, slots: tuple[HarmonicSlot, ...], starts: list[float],
             note: Note) -> "HarmonicSlot | None":
    """The planned slot `note` sounds under, or None where it sits past the grid."""
    index: int = bisect_right(starts, float(note.onset) + _EPS) - 1
    if index < 0:
        return None
    return slots[index]


def ours_tallies(
    *, genre: str, home_key: str, seed: int,
) -> tuple[dict[str, Counter], dict[str, Counter]]:
    """One composed piece's 2x2, and, per cell, which interval above the slot root its
    non-chord tones sound."""
    brief: dict = {"genre": genre, "home_key": home_key, "seed": seed}
    result = compose(brief, output_dir=None, trace=False, humanise_profile=None)
    slots: tuple[HarmonicSlot, ...] = result.plan.harmonic_grid.slots
    starts: list[float] = [float(s.start) for s in slots]
    upper: list[Note] = sorted(
        (n for n in result.notes if n.voice == _UPPER_VOICE), key=lambda n: n.onset)
    out: dict[str, Counter] = defaultdict(Counter)
    off_chord: dict[str, Counter] = defaultdict(Counter)
    for index in range(1, len(upper) - 1):
        note = upper[index]
        slot = _slot_at(slots=slots, starts=starts, note=note)
        if slot is None:
            continue
        cell: str = _class_name(
            into=_step_or_leap(note.pitch - upper[index - 1].pitch),
            out_of=_step_or_leap(upper[index + 1].pitch - note.pitch))
        is_chord_tone: bool = note.pitch % 12 in slot.chord_pcs
        out[cell][is_chord_tone] += 1
        if not is_chord_tone:
            off_chord[cell][(note.pitch - slot.root_pc) % 12] += 1
    return out, off_chord


def rate(counter: Counter) -> str:
    """`n_true/n` plus its share, or a dash where the cell is empty."""
    total: int = sum(counter.values())
    if total == 0:
        return "         --"
    return f"{counter[True]:6}/{total:<6} {counter[True] / total:.3f}"


def report(*, label: str, tallies: dict[str, Counter]) -> list[str]:
    """One line per cell of the 2x2, every statistic stated n/n beside its share."""
    total: int = sum(sum(c.values()) for c in tallies.values())
    lines: list[str] = [f"{label}: {total} decided notes. Each column is n/n then the share."]
    for cell in _CLASSES:
        lines.append(f"  {cell:12} chord tone {rate(tallies[cell])}")
    return lines


def _off_chord_lines(off_chord: dict[str, Counter]) -> list[str]:
    """Per cell: how many non-chord tones are a SEVENTH above the slot root, and the whole
    histogram of semitones above it -- so the reader sees which tone the figure adds."""
    lines: list[str] = []
    for cell in _CLASSES:
        total: int = sum(off_chord[cell].values())
        if total == 0:
            lines.append(f"  {cell:12} non-chord tones: none")
            continue
        sevenths: int = sum(n for st, n in off_chord[cell].items() if st in _SEVENTHS)
        lines.append(
            f"  {cell:12} non-chord tones {total:4}, a SEVENTH above the root "
            f"{sevenths:4}/{total:<4} {sevenths / total:.3f}; semitones above it "
            f"{dict(sorted(off_chord[cell].items()))}")
    return lines


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    if "--bach" in argv:
        db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
        for line in report(label=f"Bach {_SLICE}", tallies=bach_tallies(db=db)):
            print(line)
        print()
        for line in report(label=f"Bach {_SLICE} OCTAVE-BLIND (#0404 screen's own classifier)",
                           tallies=bach_tallies(db=db, octave_blind=True)):
            print(line)
        return 0
    assert len(argv) >= 3, (
        f"needs --bach, or <genre> <home-key> <seed> [<seed> ...], got {argv} -- e.g. "
        f"`probe_skip_chordtone.py prelude C 1 2 3`")
    genre, home_key = argv[0], argv[1]
    for seed in argv[2:]:
        tallies, off_chord = ours_tallies(genre=genre, home_key=home_key, seed=int(seed))
        for line in report(label=f"{genre} {home_key}/{seed}", tallies=tallies):
            print(line)
        for line in _off_chord_lines(off_chord):
            print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
