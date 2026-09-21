"""What a movement's LAST sonority is, read from every pitch sounding in it (#0399).

#0399 proposes a `final_sonority` checker rule -- the bass on the final slot's root, every
upper pitch a unison/octave, third or fifth above it, compound included -- because the checker
has no rule at all for the last chord and let a sarabande end on a bare fourth with 0 errors.

Its 2026-09-16 calibration put the refusal rate at 7.3% of Bach, inside the predicted band, and
then said plainly why that number cannot be trusted: it read each voice as a monophonic LINE
through the engine's note domain, which **refuses a double-stopped movement whole** -- 159 of
285 barrable movements, more than half the slice. A final chord is exactly where a keyboard
hand plays two notes at once, so the exclusion is correlated with the thing being measured, and
what survived was the thin-textured tail (unison/octave alone was 87.5% of all upper pitches,
and four thirds appeared in ninety-six movements).

This census takes the finding's own first honest option: **read the final sonority from ALL
sounding pitches, not per-voice lines.** A double stop is then two pitches of the chord rather
than a reason to refuse the movement, and no voice model is needed -- which pitches sound at an
onset is a corpus fact. The engine's `Note.voice` monophony, and the refusal that enforces it,
belong to running `check_piece` over Bach and are not required to look at a last chord.

The FINAL ONSET is the latest onset in the movement; the sonority is every note sounding across
it, held notes included (`onset <= final < onset + duration`). Notes arrive ornament-COLLAPSED
(`analysis.io.canonical_stream.signed_streams`): the corpus writes a trill as twenty-one
alternating semiquavers, and uncollapsed a movement ending in one would read as its last
auxiliary rather than the note the music ends on.

Only the INTERVAL clause is measurable here. The rule's first clause -- the bass on the final
slot's root -- reads a planned harmonic grid, and Bach's did not survive him
(`analysis.proof.corpus_check`), so a clean result here does not validate the whole rule.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.constants import PIECE_FINAL_SONORITY_CLASSES

# The intervals above the bass #0399's rule admits, as classes so compounds come with them:
# unison/octave, minor and major third, perfect fifth. Everything else -- 2nds, the fourth,
# the tritone, 6ths, 7ths -- the rule refuses. Read from the SAME constant the live checker rule
# reads (`checker.piece_checker_final`), so the rule and the measurement that calibrated it can
# never drift apart: a change to one is a change to both, by construction.
ADMITTED_CLASSES: frozenset[int] = PIECE_FINAL_SONORITY_CLASSES
_SEMITONES: int = 12

Note = tuple[Fraction, Fraction, int]


@dataclass(frozen=True)
class FinalSonority:
    """One movement's last chord: its bass and the interval class of each pitch above it."""
    onset: Fraction
    bass: int
    upper_classes: tuple[int, ...]

    @property
    def single_pitch(self) -> bool:
        """One voice has already fallen silent. #0399's P3 measured this at 22.6% against a
        predicted 5%, so the rule must ADMIT it rather than refuse an ending for having no
        interval to judge."""
        return not self.upper_classes

    @property
    def refused(self) -> bool:
        """Would #0399's interval clause refuse this ending?"""
        return any(cls not in ADMITTED_CLASSES for cls in self.upper_classes)


def final_sonority(*, notes: list[Note]) -> FinalSonority:
    """The movement's last sonority: every pitch sounding across its latest onset, held notes
    included, with the lowest taken as the bass. Pitches are deduplicated -- a unison doubled
    between two actuators is one chord member, and counting it twice would inflate the
    unison/octave share this census exists to stop over-reading."""
    assert notes, "a movement with no notes has no final sonority"
    final: Fraction = max(onset for onset, _d, _p in notes)
    sounding: set[int] = {pitch for onset, duration, pitch in notes
                          if onset <= final < onset + duration}
    assert sounding, (
        f"no note sounds across the latest onset {final} -- a note onsetting there must "
        f"have a positive duration, so this means the stream is malformed")
    bass: int = min(sounding)
    return FinalSonority(
        onset=final, bass=bass,
        upper_classes=tuple(sorted((pitch - bass) % _SEMITONES
                                   for pitch in sorted(sounding) if pitch != bass)))


def class_tally(sonorities: list[FinalSonority]) -> dict[int, int]:
    """How many upper pitches fell in each interval class, over every sonority."""
    tally: dict[int, int] = {cls: 0 for cls in range(_SEMITONES)}
    for sonority in sonorities:
        for cls in sonority.upper_classes:
            tally[cls] += 1
    return tally


def shares(sonorities: list[FinalSonority]) -> dict[str, "float | None"]:
    """`refused_share` over the movements with an interval to judge, `single_pitch_share` and
    `admitted_class_share` over all of them. A share with a zero denominator is None."""
    judged = [s for s in sonorities if not s.single_pitch]
    uppers: int = sum(len(s.upper_classes) for s in sonorities)
    admitted: int = sum(1 for s in sonorities for cls in s.upper_classes
                        if cls in ADMITTED_CLASSES)
    return {
        "refused_share": (None if not judged
                          else sum(1 for s in judged if s.refused) / len(judged)),
        "single_pitch_share": (None if not sonorities
                               else sum(1 for s in sonorities if s.single_pitch) / len(sonorities)),
        "admitted_class_share": None if not uppers else admitted / uppers,
    }
