"""Re-encode a corpus stream's written-out ornaments as one structural note plus a SIGN.

The corpus records what the source MIDI holds, so an ornament arrives as NOTES: a trill is
twenty-one alternating semiquavers. The engine models it as a SIGN (`Note.ornament`,
planner-owned, "realised by the player"). Nothing bridged the two, so every attempt to feed
real Bach into the engine met its ornaments as structural material -- finding #0235.

This is NOT a fixer and NOT quantisation (CLAUDE.md "any function that 'fixes' things is
illegal"; D008). It re-encodes the SAME music from the corpus's vocabulary into the
engine's, and it is placed on the READ side because `canonical.db` must keep recording what
the source holds.

WHAT COUNTS AS AN ORNAMENT IS CATEGORICAL, NOT A THRESHOLD. A note shorter than
`VALID_DURATIONS`'s floor is one the engine cannot compose at all (L006), which by S001 is
performance rather than score. Measured over the 15 two-part Inventions: 1,260 notes sit
below that floor, in `{1/32, 1/48, 1/24, 1/64, 3/64, 1/96}`, and there is NOT ONE on-grid
two-pitch alternation of six notes or more anywhere in the slice. So the engine's own
rhythmic vocabulary separates the two populations, and no number had to be chosen to make
it do so -- which is what keeps this off the threshold-tuning path way_of_working.md forbids.

That cut is also what makes the pass safe against its one real failure mode, OVER-collapsing.
Bach's genuine alternating figures are written ON the grid and are therefore invisible here:
BWV 774's octave drum (`57 45 57`, quavers) and BWV 783's arpeggios (`76 80 76 73`, quavers)
both survive untouched, and their `literal_repeat` faults survive with them. They are a
DIFFERENT defect (`checker/repetition.py` exempts only period-1 pedals though its docstring
names bariolage) and are filed separately rather than absorbed here (A007: one cause, one fix).

A sub-floor run that is NOT a decoration of its own first pitch is REFUSED, not guessed at:
it passes through untouched and the reason is returned alongside. That is the shape
`simultaneity_refusal` and `barring` already use -- an honest absence served as a query,
because a pass that silently reshaped an unrecognised figure would be the fixer this is not.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from common.constants import ORNAMENT_MORDENT, ORNAMENT_TRILL
from common.constants_duration import VALID_DURATIONS
from theory.metre import is_compound_metre

# The engine's composed floor. Below it a note is not composable material (L006), which is
# what makes "ornament" a property of the corpus's own numbers rather than of a judgement.
_FLOOR: Fraction = min(VALID_DURATIONS)
# How far an ornamental note may sit from the note it decorates. An ornament circles its
# main note by a step; the measured groups span at most a whole tone, and a wider leap is a
# figure, not a decoration.
_REACH: int = 2


@dataclass(frozen=True)
class SignedNote:
    """A stream note, carrying the ornament SIGN once its written-out notes are collapsed."""
    onset: Fraction
    duration: Fraction
    pitch: int
    ornament: str | None = None


def beat_length(*, metre: tuple[int, int]) -> Fraction:
    """The metre's beat: a dotted unit in compound metre, a plain one otherwise.

    `theory.metre.is_compound_metre` is the single authority for that grouping (it is the
    one that correctly reads simple triple 3/8 as NOT compound), so this does not re-decide
    it -- a second opinion here is exactly how 3/8 came to be mis-tested elsewhere (#0234).
    """
    return (Fraction(3, metre[1]) if is_compound_metre(metre=metre)
            else Fraction(1, metre[1]))


def _decorates_first(run: Sequence[SignedNote]) -> bool:
    """True when every note of `run` lies within a step of the note the run begins on."""
    return all(abs(n.pitch - run[0].pitch) <= _REACH for n in run)


def _collapsed(run: Sequence[SignedNote], *, beat: Fraction) -> SignedNote:
    """`run` as its structural note: the pitch it begins on, spanning the whole group.

    The main note is the one the group STARTS on, which is what the corpus's encodings
    agree on across every measured shape -- BWV 772's `72 71 72 71` resolving to 72, BWV
    783's `69 68` resolving to 69, BWV 778's `47 48 ...` beginning and ending on 47.
    """
    span: Fraction = run[-1].onset + run[-1].duration - run[0].onset
    return SignedNote(
        onset=run[0].onset, duration=span, pitch=run[0].pitch,
        ornament=ORNAMENT_TRILL if span >= beat else ORNAMENT_MORDENT)


def _refusal(run: Sequence[SignedNote]) -> str:
    reach: int = max(abs(n.pitch - run[0].pitch) for n in run)
    return (f"onset {run[0].onset}: {len(run)} sub-{_FLOOR} notes reaching {reach} "
            f"semitones from the pitch they begin on ({run[0].pitch}), so they do not "
            f"decorate it. Pitches {[n.pitch for n in run]}. Left uncollapsed: naming "
            f"the shape would be a guess, and reshaping it would make this a fixer.")


def collapse_stream(*, notes: Sequence[SignedNote],
                    metre: tuple[int, int]) -> tuple[list[SignedNote], tuple[str, ...]]:
    """One ACTUATOR's onset-ordered stream with its ornaments signed, plus any refusals.

    Per actuator because an ornament is played by one hand: a run pooled across actuators
    would interleave two lines and read their alternation as a trill neither plays. The
    actuator is the corpus's given read unit, so no voice surface is invented here.
    """
    assert notes, "collapse_stream: an empty stream has no ornaments; pass the actuator's notes."
    beat: Fraction = beat_length(metre=metre)
    out: list[SignedNote] = []
    refusals: list[str] = []
    index: int = 0
    while index < len(notes):
        if notes[index].duration >= _FLOOR:
            out.append(notes[index])
            index += 1
            continue
        end: int = index
        while end < len(notes) and notes[end].duration < _FLOOR:
            end += 1
        run: Sequence[SignedNote] = notes[index:end]
        if _decorates_first(run):
            out.append(_collapsed(run, beat=beat))
        else:
            refusals.append(_refusal(run))
            out.extend(run)
        index = end
    return out, tuple(refusals)
