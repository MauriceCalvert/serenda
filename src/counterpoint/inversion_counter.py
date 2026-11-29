# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units

"""The FREE COUNTER-LINE an inversion entry sets against the inverted subject (#0368).

Bach does not accompany an inverted subject with the countersubject. Over the two-part inventions (canonical.db,
BWV 772-786), 3 of 3 exact inverted statements (K=5) and 19 of 23 tolerant ones (K=5, one step) are set against
free counterpoint, 1 against the upright countersubject and none against the inverted one. The countersubject, built
for the upright subject, moves largely parallel to the inverted one, and no gate had certified that combination.

So the counter-line is CONSTRUCTED against the inverted subject, the way the line frame's countersubject is built
against its subject (`cs_build_compose`, from Bach's countersubject figures, inside the envelope that keeps the
pair gate and the octave inversion clean), then certified as a pair would be: clean where it sounds as constructed
(the counter-line below) and at the octave exchange (above, where a lower-voice-led entry seats it). The inverted
subject is the renderer's mirror, degrees about the first degree and pitch levels negated
(`entry_renderer_treatments._inverted_degrees`). The line lands on a degree consonant with the inverted subject's
last note -- a third, fifth or sixth from it, never the unison, a second or a seventh -- and CLOSES with it (cs_build_rhythm, 2026-09-30): struck with the
inverted subject's last note, the two a different pair of notes of some major or minor triad
(`law_close.closing_triads` -- the library's home-or-IV rule reads the frame's final chord, which an entry
inside a piece does not have).

The counter-line carries the KEEP-MOVING obligation with the rest of the construction (#0498,
`cs_build_motion`): it may not stand still through a half bar the inverted subject stands still through, so an
inversion entry cannot go limp with both lines marking time -- except at the close, where both hold their last
notes together by construction (countersubject_close.md). Measured before the close, over the first 200 rows of each frame the
live genres draw, that changes the line on 4 line-frame and 6 invertible-frame rows, and costs one of the 200 its
inversion entry.

Deterministic, and one statement for every reader: the draw is seeded by the pair's own lines, in its mode's
canonical key, so the planner, the harmonic planner and the renderer read the same line in any key. None when no
draw constructs, keeps moving and certifies: the pair does not admit an inversion entry, as a pair without a
certified offset admits no stretto.
"""
import random
import zlib
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

from common.domain import GeneratedSubjectPair, Subject, SubjectZones
from counterpoint.certify import invertibility_profile
from counterpoint.cs_build_compose import ConstructedLine, compose_countersubject
from counterpoint.cs_build_table import figure_table_for
from counterpoint.law_close import closing_triads

# Constructed draws tried, each with the composer's own draft budget (cs_build_pairs._ATTEMPTS).
_DRAWS: int = 20
_ATTEMPTS: int = 16
# Diatonic steps from the inverted subject's last note a counter-line may land on: third, fifth, sixth. The
# unison/octave is no close (law_close: two DIFFERENT notes of a triad); the second and seventh (1, 6 steps) are
# not landings.
_LANDING_STEPS: frozenset[int] = frozenset({2, 4, 5})
_OCTAVE_INTERVAL: int = 8
_CANONICAL_KEY: dict[str, str] = {"major": "C", "minor": "Am"}


@dataclass(frozen=True)
class CounterLine:
    """The free counter-line: degrees 1-based, pitch levels from 0, whole-note durations."""

    degrees: tuple[int, ...]
    pitch_levels: tuple[int, ...]
    durations: tuple[Fraction, ...]


def inverted_subject_degrees(subject_degrees: list[int]) -> list[int]:
    """The subject mirrored about its first degree -- the renderer's inversion."""
    anchor: int = subject_degrees[0]
    return [((2 * anchor - d - 1) % 7) + 1 for d in subject_degrees]  # lawcheck: L028 diatonic-degree wrap (an identity)


def inversion_counter(pair: GeneratedSubjectPair) -> CounterLine | None:
    """The certified free counter-line against *pair*'s inverted subject, or None when the pair admits none."""
    return _construct(
        subject_degrees=tuple(pair.subject_degrees), subject_pitch_levels=tuple(pair.subject_pitch_levels),
        durations=tuple(pair.subject_durations), zones=pair.zones,
        mode="minor" if pair.home_key.endswith("m") else "major", metre=(pair.metre[0], pair.metre[1]))


@lru_cache(maxsize=64)
def _construct(*, subject_degrees: tuple[int, ...], subject_pitch_levels: tuple[int, ...],
               durations: tuple[Fraction, ...], zones: SubjectZones, mode: str,
               metre: tuple[int, int]) -> CounterLine | None:
    degrees: list[int] = inverted_subject_degrees(list(subject_degrees))
    inverted: Subject = Subject(
        degrees=tuple(degrees), pitch_levels=tuple(-pl for pl in subject_pitch_levels),
        durations=durations, alteration=None, zones=zones, gesture="inversion",
        home_key=_CANONICAL_KEY[mode], metre=metre)
    last: int = degrees[-1]
    landings: frozenset[int] = frozenset(((last - 1 + s) % 7) + 1 for s in _LANDING_STEPS)  # lawcheck: L028 diatonic-degree wrap (an identity)
    seed: int = zlib.crc32(repr((degrees, inverted.pitch_levels, inverted.durations, mode)).encode("utf-8"))
    rng: random.Random = random.Random(seed)
    table = figure_table_for(metre)
    for _ in range(_DRAWS):
        # restrike_max None: a compose-time counter-line, which R1 (the library sweep's cap) exempts.
        line: ConstructedLine | None = compose_countersubject(
            subject=inverted, arrival_degrees=landings, table=table, rng=rng, attempts=_ATTEMPTS, restrike_max=None,
            close_chords=closing_triads())
        if line is not None and _certified(inverted=inverted, line=line):
            return CounterLine(degrees=line.degrees, pitch_levels=line.pitch_levels, durations=line.durations)
    return None


def _certified(*, inverted: Subject, line: ConstructedLine) -> bool:
    """The inverted subject and its counter-line as a pair: octave-invertible, the certification the exposition's
    countersubject carries, so the line is clean below the inverted subject and above it. Only the lines, key and
    metre are read (`certify.invertibility_profile`); the answer is the subject's own, unread."""
    as_pair: GeneratedSubjectPair = GeneratedSubjectPair(
        subject_degrees=list(inverted.degrees), subject_durations=list(inverted.durations),
        answer_degrees=list(inverted.degrees), answer_durations=list(inverted.durations), answer_type="octave",
        cs1_degrees=list(line.degrees), cs1_durations=list(line.durations), cs2_degrees=None, cs2_durations=None,
        subject_pitch_levels=list(inverted.pitch_levels), cs1_pitch_levels=list(line.pitch_levels),
        cs2_pitch_levels=None, zones=inverted.zones, home_key=inverted.home_key, metre=inverted.metre)
    return _OCTAVE_INTERVAL in invertibility_profile(as_pair).distances
