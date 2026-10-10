"""#0399: the piece's LAST sonority -- no rule judged it, and a bare fourth shipped clean.

`check_piece` policed every vertical in a piece except the one the ear remembers. #0387's bug
ended sarabande Am/1022 on a bare fourth (D5 over A2) and the checker reported 0 errors and 0
warnings, so E010 let an unresolved ending through its gate. `cadence_voice_geometry.
_assert_drawn_third` covers only a close that drew a `third_quality`; retrieved finals, octave and
open closes, the canon and weave closes, and any later stage that moves a final note are all
outside it. Nothing read the finished surface's last chord.

THE RULE, and only this half of it. Every pitch sounding across the piece's latest onset must lie a
unison/octave, a third (either quality, so a Picardy third holds) or a fifth above the lowest of
them, compound intervals included (`common.constants.PIECE_FINAL_SONORITY_CLASSES`). A fourth,
sixth, second, seventh or tritone above the bass is the fault. #0399's other clause -- that with a
grid the bass sits on the final slot's root -- is deliberately NOT implemented here: it reads a
planned artefact, Bach's grid did not survive him, and it could not be calibrated. The interval
clause was, over 312 canonical movements, and refuses 6.4% of them.

TWO THINGS THE CALIBRATION FORCED, and both are the easy ones to get wrong:

* **A single-pitch ending is ADMITTED, explicitly.** 20% of the movements measured end with one
  voice already silent, so a rule demanding an interval would refuse a fifth of Bach outright.
* **The sonority is read from the PITCHES, not from per-voice lines.** The sketch proposed
  `theory.voice_line`, whose line rule (`_line_note`) keeps ONE member of a double stop (the lowest
  of an unmarked one) -- which on a final sonority discards exactly the chord members that make an
  ending complete. A pitch
  doubled between two voices is ONE chord member here, so a unison does not read as a chord.

TIER: an error, joining the E010 gate (operator ruling 2026-09-21). Nothing here infers "is this a
fragment" from the notes, which would be guessing -- a FRAGMENT gate drops the kind itself, because
it alone knows it is holding a mid-piece span whose last note is not a close. Two mechanisms, and
the first covers most of them: a gate filtering by an ALLOW-list (`TWO_VOICE_HARD_ERROR_KINDS`,
`PAIR_GATE_HARD_KINDS` -- the two-voice subject, seat and DCP gates) never admits the kind at all.
A gate filtering by a DENY-list must name it, and reads
`common.constants_piece.PIECE_ENDING_SCOPED_KINDS` to do so -- the ONE executable home for
"this verdict is about the close, so only a whole-piece gate owns it". That set exists because the
enumeration was originally kept by hand and missed the entry realisation gate
(`planner.entry_planner_build._search_anchor_grid`), which scored a phantom ending error against
every candidate entry and so outranked every real quality term (see #0399's own correction).
"""
from __future__ import annotations

from fractions import Fraction

from checker.piece_checker_faults import PieceFault
from common.constants import PIECE_FINAL_SONORITY_CLASSES
from common.domain import Note
from common.ticks import Ticks, of_ticks

_KIND: str = "final_sonority"
_SEMITONES: int = 12
# Class -> what a reader of the fault should see it called.
_INTERVAL_NAMES: tuple[str, ...] = (
    "unison/octave", "minor 2nd", "major 2nd", "minor 3rd", "major 3rd", "perfect 4th",
    "tritone", "perfect 5th", "minor 6th", "major 6th", "minor 7th", "major 7th")


def _final_pitches(notes: list[Note]) -> tuple[Ticks, dict[int, int]]:
    """The piece's latest onset, and `{pitch -> the voice sounding it}` for every pitch sounding
    ACROSS that onset (held notes included). A pitch doubled between voices keeps the lowest
    voice index -- it is one chord member, and which voice is named only steers the diagnosis."""
    final: int = max(n.onset.ticks for n in notes)
    sounding: dict[int, int] = {}
    for note in sorted(notes, key=lambda n: (n.pitch, n.voice)):
        if note.onset.ticks <= final < note.onset.ticks + note.duration.ticks:
            sounding.setdefault(note.pitch, note.voice)
    return of_ticks(final), sounding


def check_final_sonority(*, notes: list[Note]) -> list[PieceFault]:
    """The `final_sonority` fault, or none. Empty for an empty piece and for an ending that
    sounds ONE pitch -- there is no interval to judge, and that is not a fault (module docstring)."""
    if not notes:
        return []
    final, sounding = _final_pitches(notes)
    assert sounding, (
        f"no note sounds across the latest onset {final} -- every note has a positive duration "
        f"(check_piece asserts it), so this means the note list is malformed")
    if len(sounding) < 2:
        return []
    bass: int = min(sounding)
    bad: list[int] = [pitch for pitch in sorted(sounding)
                      if (pitch - bass) % _SEMITONES not in PIECE_FINAL_SONORITY_CLASSES]
    if not bad:
        return []
    named: str = ", ".join(
        f"{pitch} ({_INTERVAL_NAMES[(pitch - bass) % _SEMITONES]} above the bass)" for pitch in bad)
    return [PieceFault(
        kind=_KIND, onset=final,
        voices=tuple(sorted({sounding[bass]} | {sounding[pitch] for pitch in bad})),
        detail=(f"the final sonority is not a triad over its bass {bass}: {named}. A final chord "
                f"admits only a unison/octave, a third or a fifth above the bass (#0399)"),
    )]
