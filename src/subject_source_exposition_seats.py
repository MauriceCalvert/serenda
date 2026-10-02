"""A two-line piece's SEATS on a consort -- a Tier-1 static gate beside `subject_source_admits`.

`exposition_seats(pair, instruments, key, answer_key)` returns the reasons a subject pair cannot be played by the
consort's two single-line players (empty = admitted), computed WITHOUT composing: each of its lines -- the SUBJECT,
the ANSWER (the pair's own, tonal or real, in its home-key degrees, `theory.harmony.answer_pitch_levels`) and the
COUNTERSUBJECT -- must SEAT, at some octave with every note inside, on BOTH players' every actuator compass, in the
home *key* and in the *answer_key*. Both players, because a duetto's later entries state every line in either part
(the exposition alone -- the leader's subject, the follower's answer -- was measured: it kept recorder_duo's and
oboe_violone's later-entry `range` errors and pushed recorder_alto_bassoon to three).

THE SEAT IS NOT THE SPAN. `subject_source_admits` gates a line's span against the narrowest compass, which is
octave-invariant; a seat is not -- it depends on the line's pitch classes, so on the key. A 17-semitone answer on
the bass recorder's 23 semitones (F3-E5) seats in only 6 of the 12 keys: the span gate admitted the duetto
recorder_duo G/1000's subject, whose answer in D seats nowhere there, and the checker reported its `range` errors
(bars 2 and 17). Two lines only: a woven three-line frame's itinerary seats its lines by part homes, not by this
exposition (its own itinerary gate refuses a subject it cannot seat).
"""
from functools import lru_cache

from common.constants import INSTRUMENTS_DIR
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain_subject import GeneratedSubjectPair
from playability.playability_schema_loader import load_instrument_reach
from theory.harmony import answer_pitch_levels
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key

# A two-part exposition: the leader and the follower.
_PLAYERS: int = 2


@lru_cache(maxsize=None)
def _compasses(name: str) -> tuple[tuple[int, int], ...]:
    """Every actuator's compass (lowest, highest MIDI) of one instrument."""
    return tuple((a.lo, a.hi) for a in load_instrument_reach(INSTRUMENTS_DIR / f"{name}.yaml").actuators)


def seats(*, midis: list[int], compass: tuple[int, int]) -> bool:
    """Whether the line seats inside *compass* at some octave (every note in range)."""
    lo, hi = compass
    shift: int = -((min(midis) - lo) // PIECE_OCTAVE_SEMITONES) * PIECE_OCTAVE_SEMITONES   # the lowest shift clearing lo
    return max(midis) + shift <= hi


def _midis(*, degrees: list[int], pitch_levels: list[int], key: str) -> list[int]:
    """The line in *key* at a fixed octave (the seat test shifts it by octaves)."""
    root_pc, mode = parse_key(key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    base_pos: int = 4 * 7 + (degrees[0] - 1)  # lawcheck: L028 diatonic base position (octave*7 + degree-1), same unit
    return [diatonic_pos_to_midi(pos=base_pos + pl, root_pc=root_pc, scale=scale) for pl in pitch_levels]


def exposition_seats(*, pair: GeneratedSubjectPair, instruments: tuple[str, ...], key: str,
                     answer_key: str) -> list[str]:
    """Reasons the two-part exposition cannot seat on the consort (module docstring)."""
    assert len(instruments) == _PLAYERS, (
        f"exposition_seats reads a two-part exposition; the consort binds {len(instruments)} single-line players "
        f"{list(instruments)} -- call it on a two-line frame with two players only")
    answer_levels: list[int] = answer_pitch_levels(pair.subject_degrees, pair.answer_degrees, pair.subject_pitch_levels)
    lines = (("subject", pair.subject_degrees, pair.subject_pitch_levels),
             ("answer", pair.answer_degrees, answer_levels),
             ("countersubject", pair.cs1_degrees, pair.cs1_pitch_levels))
    return [f"the {label} in {in_key} has no octave seat on {name} {compass}"
            for label, degrees, levels in lines for in_key in (key, answer_key) for name in instruments
            for compass in _compasses(name)
            if not seats(midis=_midis(degrees=degrees, pitch_levels=levels, key=in_key), compass=compass)]
