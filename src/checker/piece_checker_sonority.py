"""The SONORITY predicates: what one part SOUNDS at an attack -- its line note and the members struck with it -- and
the vertical relations the sonority kinds test on it (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S4.3).

A voice's line (`theory.voice_line.voice_lines`, the line rule) is what the LINE kinds read: parallels, repeats,
resolutions. The SONORITY kinds -- `range`, `unwarranted_chromatic`, `unresolved_struck_second` (ERRORs),
`voice_crossing` and `voice_unison` on the hand envelope, `cross_relation`, `exposed_second` -- read a line note
together with its group's other members (`theory.voice_line.voice_members`, marked grip tones and the legacy
producers' unmarked members alike: the physical pitches).

ONE home for the per-vertical rules (L017): the checker's kinds and the grip search (`surface.surface_grip_cost`)
call these same functions, so the search's veto and pricing can never drift from what the checker reports --
`struck_second` (the literal 2nd both the struck-second ERROR and the exposed-over-sustain kind read),
`exposed_second` (the whole weak-beat test at one vertical: the beat, the minimum length, the pedal on the second's
lower pitch, the leap isolation), `raised_natural` (the raise a pitch makes under its slot's harmonic warrant, WITH
its line's melodic-minor ascent -- the clause both halves of the cross relation must read, `grid_harmony_warrant.
licit_raise_of`), and the envelope relations.

For a chordless voice every predicate reduces to today's one-pitch reading, so a piece without same-voice chords is
judged exactly as before.
"""
from collections.abc import Mapping
from fractions import Fraction
from types import MappingProxyType

from common.constants import PIECE_STEP_MAX_SEMITONES, PIECE_VERTICAL_MIN_DURATION
from common.domain import HarmonicSlot, Note
from theory.grid_harmony import natural_scale_pcs
from theory.grid_harmony_warrant import licit_raise_of
from theory.metre import bar_length, is_strong_beat_onset

from checker.piece_checker_timeline import _is_pedal_index

# voice -> line note onset tick -> the group's non-line members (theory.voice_line.voice_members).
Members = Mapping[int, Mapping[int, tuple[Note, ...]]]
# No members anywhere: the line-only reading, for a caller whose notes carry no same-voice chord by construction
# (the episode crossing gates) and for every partial fixture.
NO_MEMBERS: Members = MappingProxyType({})
# A literal minor or major second in semitones: the adjacent clash the ear catches (not a compound 9th).
SECOND_CLASSES: frozenset[int] = frozenset({1, 2})


def sounding(note: Note, members: Members) -> tuple[int, ...]:
    """The pitches *note*'s part strikes with it: the line note first, then its group's members in pitch order."""
    return (note.pitch,) + tuple(m.pitch for m in members.get(note.voice, {}).get(note.onset.ticks, ()))


def hands_cross(upper: tuple[int, ...], lower: tuple[int, ...]) -> bool:
    """The UPPER part's envelope reaches below the lower part's: its lowest sounding pitch under the other's highest."""
    return min(upper) < max(lower)


def shared_key(a: tuple[int, ...], b: tuple[int, ...]) -> bool:
    """Two parts sound one key at once (a unison on the envelope)."""
    return bool(set(a) & set(b))


def steps_on_any(*, nxt: tuple[int, ...], pitch: int) -> bool:
    """Some pitch of the next attack *nxt* lies a step from *pitch*: *pitch* MOVES on by step through that attack,
    whichever of its pitches carries it. A repeat is no step (docs/Tier3_Design/toccata.md S6s.9: a re-struck note
    does not treat the clash; Bach 0 -> 0 under this rule in the inventions and sinfonias)."""
    return any(1 <= abs(p - pitch) <= PIECE_STEP_MAX_SEMITONES for p in nxt)


def struck_second(a: int, b: int) -> bool:
    """Pitches *a* and *b* lie a literal minor or major second apart (`SECOND_CLASSES`)."""
    return abs(a - b) in SECOND_CLASSES


def raised_natural(*, pitch: int, slot: HarmonicSlot, into_slot: HarmonicSlot | None) -> int | None:
    """The natural pitch class *pitch* RAISES under *slot*'s harmonic warrant -- with its line's melodic-minor ascent
    into *into_slot* (`piece_checker_chromatic._ascent_slot`; a member takes its line note's) -- or None when the
    pitch is diatonic or no warrant reaches it (`unwarranted_chromatic`'s case, never a cross relation)."""
    pc: int = pitch % 12  # lawcheck: L028 pitch-class wrap
    if pc in natural_scale_pcs(key=slot.local_key):
        return None
    return licit_raise_of(pc=pc, slot=slot, into_slot=into_slot)


def leap_isolated(vnotes: list[Note], idx: int, position: Fraction) -> bool:
    """The line note at *idx*, sounding at *position*, ATTACKS there and is both approached and left by leap (or has
    no contiguous step neighbour on either side): melodically isolated -- neither a passing/neighbour tone nor a
    suspension. A note held into *position* is never isolated. A member's isolation is its line note's."""
    cur: Note = vnotes[idx]
    if cur.onset < position:
        return False
    prv: Note | None = vnotes[idx - 1] if idx > 0 else None
    nxt: Note | None = vnotes[idx + 1] if idx + 1 < len(vnotes) else None
    approached_by_step: bool = (
        prv is not None and prv.onset + prv.duration == cur.onset
        and 0 < abs(cur.pitch - prv.pitch) <= PIECE_STEP_MAX_SEMITONES)
    left_by_step: bool = (
        nxt is not None and nxt.onset == cur.onset + cur.duration
        and 0 < abs(nxt.pitch - cur.pitch) <= PIECE_STEP_MAX_SEMITONES)
    return not approached_by_step and not left_by_step


def exposed_second(
    *, at: Fraction, a_line: list[Note], ia: int, a_pitches: tuple[int, ...], b_line: list[Note], ib: int,
    b_pitches: tuple[int, ...], metre: tuple[int, int],
) -> tuple[int, int] | None:
    """The `exposed_second` vertical (#0062) at instant *at*, where line note *ia* of *a_line* (sounding *a_pitches*)
    meets line note *ib* of *b_line* (sounding *b_pitches*): the first pitch pair a literal adjacent second apart, on a
    WEAK beat, both notes at least the vertical minimum long, the second's LOWER pitch not a pedal, and one of the two
    line notes leap-isolated -- else None. (A strong-beat second is `unprepared_dissonance`'s; wider dissonances are
    idiomatic in passing.)"""
    if is_strong_beat_onset(onset=at, metre=metre):
        return None
    second: tuple[int, int] | None = next(((pa, pb) for pa in a_pitches for pb in b_pitches
                                          if 0 < abs(pa - pb) <= PIECE_STEP_MAX_SEMITONES), None)
    if second is None or min(a_line[ia].duration, b_line[ib].duration) < PIECE_VERTICAL_MIN_DURATION:
        return None
    lower_line, lower_idx = (a_line, ia) if second[0] <= second[1] else (b_line, ib)
    if _is_pedal_index(vnotes=lower_line, idx=lower_idx, bl=bar_length(metre=metre)):
        return None
    isolated: bool = leap_isolated(a_line, ia, at) or leap_isolated(b_line, ib, at)
    return second if isolated else None
