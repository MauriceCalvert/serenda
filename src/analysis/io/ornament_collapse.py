"""Re-encode a corpus stream's written-out ornaments as one structural note plus a SIGN.

The corpus records what the source MIDI holds, so an ornament arrives as NOTES: a trill is
twenty-one alternating semiquavers. The engine models it as a SIGN (`Note.ornament`,
planner-owned, "realised by the player"). Nothing bridged the two, so every attempt to feed
real Bach into the engine met its ornaments as structural material -- finding #0235.

This is NOT a fixer and NOT quantisation (CLAUDE.md "any function that 'fixes' things is
illegal"; D008). It re-encodes the SAME music from the corpus's vocabulary into the
engine's, and it is placed on the READ side because `canonical.db` must keep recording what
the source holds.

WHAT COUNTS AS AN ORNAMENT IS CATEGORICAL, NOT A THRESHOLD. A note the engine cannot
compose at all -- one NOT IN `VALID_DURATIONS` (L006) -- is by S001 performance rather than
score. This is a MEMBERSHIP test, not a "shorter than the floor" one: since the demisemiquaver
returned (2026-08-03) the composable value 1/32 is score, while the uncomposable off-grid
values are ornaments whether or not they are numerically smaller than 1/32. Measured over the
15 two-part Inventions: 1,260 notes sit off the composed grid, in `{1/48, 1/24, 1/64, 3/64,
1/96}` (a corpus 1/32 is now composable, so it is NOT among them), and there is NOT ONE on-grid
two-pitch alternation of six notes or more anywhere in the slice. So the engine's own rhythmic
vocabulary separates the two populations, and no number had to be chosen to make it do so --
which is what keeps this off the threshold-tuning path way_of_working.md forbids.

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

# What makes a note an ornament: a duration the engine CANNOT COMPOSE (L006), i.e. one not in
# `VALID_DURATIONS`. This is a property of the corpus's own numbers, not a judgement or a tuned
# threshold -- the composition vocabulary decides it, and no number is chosen here.
#
# It is a MEMBERSHIP test, not a `< min(VALID_DURATIONS)` one, and the difference is load-bearing
# since 2026-08-03. The demisemiquaver was reinstated, so `min(VALID_DURATIONS)` fell 1/16 -> 1/32:
# a corpus 1/32 became composable and left the ornament population (correctly -- the engine can
# now compose it, so by S001 it is score). But `< 1/32` would then MISS the triplet/off-grid
# ornaments that are numerically LARGER than 1/32 yet still uncomposable -- 1/24 (BWV 772's own
# mordent) and 3/64 -- and fail to collapse them. Membership catches exactly the intended set:
# of the 1,260 measured sub-floor notes in the 15 Inventions, `{1/48, 1/24, 1/64, 3/64, 1/96}`
# are uncomposable (ornaments) and only 1/32 is composable (score).
#
# The docstring's headline evidence -- no on-grid two-pitch alternation of six notes or more
# anywhere in the slice -- was measured at the OLD 1/16 floor and has NOT been re-measured; that
# is a claim about ON-grid (composable) runs, orthogonal to this off-grid membership test, and it
# still awaits re-measurement before being relied on.


def _is_ornamental(duration: Fraction) -> bool:
    """True when `duration` is one the engine cannot compose (not in `VALID_DURATIONS`) -- an
    ornament's grain, off the composed grid (a triplet or sub-32nd value)."""
    return duration not in VALID_DURATIONS
# How far an ornamental note may sit from the note it decorates. An ornament circles its
# main note by a step; the measured groups span at most a whole tone, and a wider leap is a
# figure, not a decoration.
_REACH: int = 2
# The shortest run that counts as an ALTERNATION: two full cycles. Categorical, not tuned --
# a figure that does not repeat is not an alternation, whatever its length. It is also the
# guard that keeps an arpeggio out of the compound-ornament path (#0237): a sub-floor
# `76 80 76 73` has no two-pitch suffix at all, and `[76, 74, 73]` has one of only two notes.
_MIN_ALTERNATION_NOTES: int = 4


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


def _decorates(run: Sequence[SignedNote], *, main: int) -> bool:
    """True when every note of `run` lies within a step of its structural note."""
    return all(abs(n.pitch - run[main].pitch) <= _REACH for n in run)


def _alternation_start(run: Sequence[SignedNote]) -> int | None:
    """Where the run's longest two-pitch ALTERNATION begins, or None if it has none.

    At least `_MIN_ALTERNATION_NOTES` -- two full cycles -- because something that does not
    repeat is not an alternation. That is also what keeps an arpeggio out.
    """
    for start in range(max(0, len(run) - _MIN_ALTERNATION_NOTES + 1)):
        tail: Sequence[SignedNote] = run[start:]
        if len({n.pitch for n in tail}) != 2:
            continue
        if all(tail[k].pitch == tail[k - 2].pitch for k in range(2, len(tail))):
            return start
    return None


def _main_index(run: Sequence[SignedNote]) -> int | None:
    """Which note of `run` carries the sign, or None to refuse the run.

    The first pitch first, which is the rule this pass has always applied and is right for
    every SIMPLE ornament the corpus holds: BWV 772's `72 71 72 71` resolving to 72, BWV
    783's `69 68` mordent, BWV 778's `47 48 ...`, and a lone sub-floor grace note.

    A COMPOUND ornament is the case that rule could not name (#0237) -- an approach figure
    (a slide, an Anschlag) running into an alternation, where the main note is one the group
    ARRIVES at, so the first pitch sits a third or a fourth away and the whole group was
    refused. Where the first pitch does not work, the note the ALTERNATION is on is tried:
    `[69, 71, 73, 71, 73, ...]` is one approach note into a 71/73 alternation, and 71 is the
    written note.

    STRICTLY ADDITIVE, which is what makes it safe. The alternation is consulted only after
    the first-pitch anchor has failed, so no run this pass used to collapse can change its
    answer -- the widening can only turn a refusal into a naming, never the reverse.
    """
    if _decorates(run, main=0):
        return 0
    start: int | None = _alternation_start(run)
    if start is None or not _decorates(run, main=start):
        return None
    return start


def _collapsed(run: Sequence[SignedNote], *, main: int, beat: Fraction) -> SignedNote:
    """`run` as its structural note: the pitch its alternation is on, spanning the whole
    group -- approach included, because the approach sounds in that time and is realised
    by the player from the sign."""
    span: Fraction = run[-1].onset + run[-1].duration - run[0].onset
    return SignedNote(
        onset=run[0].onset, duration=span, pitch=run[main].pitch,
        ornament=ORNAMENT_TRILL if span >= beat else ORNAMENT_MORDENT)


def _refusal(run: Sequence[SignedNote]) -> str:
    """Why this run was left alone. Reported against the FIRST pitch, because that is the
    anchor that failed first and the one the reader can see; where an alternation was tried
    too, it is named so the refusal is not mistaken for the simple case."""
    reach: int = max(abs(n.pitch - run[0].pitch) for n in run)
    tried: str = ("" if _alternation_start(run) is None
                  else " Its alternation was tried too and does not decorate it either.")
    return (f"onset {run[0].onset}: {len(run)} uncomposable notes reaching {reach} "
            f"semitones from the pitch they begin on ({run[0].pitch}), so they do not "
            f"decorate it.{tried} Pitches {[n.pitch for n in run]}. Left uncollapsed: "
            f"naming the shape would be a guess, and reshaping it would make this a fixer.")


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
        if not _is_ornamental(notes[index].duration):
            out.append(notes[index])
            index += 1
            continue
        end: int = index
        while end < len(notes) and _is_ornamental(notes[end].duration):
            end += 1
        run: Sequence[SignedNote] = notes[index:end]
        main: int | None = _main_index(run)
        if main is not None:
            out.append(_collapsed(run, main=main, beat=beat))
        else:
            refusals.append(_refusal(run))
            out.extend(run)
        index = end
    return out, tuple(refusals)
