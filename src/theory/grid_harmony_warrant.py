"""theory.grid_harmony_warrant -- the HARMONIC warrant of a pitch in its slot (amended L007/L010).

One statement of "a slot licenses this pitch", read by the piece checker (which reports a chromatic the
slot does not license) and by the harmonic planner (which chooses an entry window's chord so that every
chromatic the lines sound is licensed, #0462). Pure functions of a HarmonicSlot -- and, for L010's
RETRIEVED-GESTURE clause, of a key (`key_contract_licit`): the one statement of the chromatic contract a
verbatim Bach final is drawn by (cadence_retrieval) and held to again at the deployment gate (the piece
checker), so the draw and the gate cannot disagree about it (L017, L030).
"""

from common.domain import HarmonicSlot
from theory.grid_harmony import natural_scale_pcs
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_MELODIC_ST, MINOR_SCALE_ST

_PCS: int = 12
_SUBMEDIANT_INDEX: int = 5
_LEADING_TONE_INDEX: int = 6
_SEMITONE: int = 1
# The tones a key sounds by its OWN scale forms, relative to its tonic. Minor unions the natural and the
# melodic forms (the harmonic form's raised 7th is the melodic form's too): its raised 6th and 7th are
# the minor key's own tones, not chromatics borrowed from elsewhere.
_KEY_FORMS: dict[str, frozenset[int]] = {
    "major": frozenset(MAJOR_SCALE_ST),
    "minor": frozenset(MINOR_SCALE_ST) | frozenset(MINOR_MELODIC_ST),
}


def natural_form(pc: int, slot: HarmonicSlot) -> int | None:
    """The natural pitch class *pc* is the RAISE OF, according to the slot's own
    declaration -- or None when the slot declares no raise that reaches it.

    **There is one direction to ask about** (operator ruling 2026-09-14, #0360). Internal
    spelling is sharp-only, so a non-diatonic pitch class is a raised natural; the flat
    reading of the same pitch class is an engraving decision and never a warrant. This used
    to consult a second, LOWERED channel, and that is precisely how the bug it now rejects
    got through: a G-minor slot declared pc 6 a "lowered G", `pitch_name` named the note
    F-sharp, and this function licensed the F-sharp by way of the G-flat -- an unwarranted
    chromatic passing as warranted modal mixture, with the piece reporting error-clean."""
    raised_from: int = (pc - 1) % _PCS  # lawcheck: L028 pitch-class wrap
    if raised_from in slot.raised_natural_pcs:
        return raised_from
    return None


def licit_raise_of(
    pc: int, slot: HarmonicSlot, into_slot: HarmonicSlot | None = None,
) -> int | None:
    """The natural pitch class a LICENSED chromatic *pc* raises in its slot -- or None when the
    slot licenses no raise that reaches it.

    The two harmonic warrants for a chromatic, in one place: a raise the slot DECLARES
    (`natural_form`, the leading tone under a functioning dominant) and the melodic-minor 6th,
    licensed by the slot raising the 7th rather than by any declaration reaching the 6th itself.
    Read by `pitch_is_licit` and by the checker's false-relation test, which must see every raise
    the warrant admits: when it read `natural_form` alone, a raised 6th sounding against its
    natural 6th in the other voice was licit to one check and invisible to the other (the
    countersubject's B natural against the subject's B-flat in D minor, blind Bob, 2026-09-16).

    **`into_slot` widens the melodic-minor clause from SLOT-scoped to LINE-scoped** (L010 as
    amended by the operator 2026-09-22, #0411). The ascent does not have to finish inside the
    slot it starts in: a line may sound the raised 6th under the PRE-DOMINANT and reach the
    leading tone only in the dominant it steps into. `into_slot` is the slot the line is heading
    into, and the caller passes it ONLY when the next note is a whole tone above -- so the two
    conditions together are the ruling's words, *"a raised 6th of a minor local key stepping by a
    whole tone into a raised 7th that is itself licit in its own slot"*. Default None is the
    slot-scoped reading unchanged, so every caller that does not know the line is bit-for-bit as
    before.

    **Why the arithmetic is self-consistent and the next note needs no separate test.** In minor
    the flat 6th and flat 7th are a whole tone apart, so `raised-6 + 2` IS the raised 7th. A whole
    tone above the raised 6th therefore lands on exactly the pitch class `into_slot` must declare
    raised for this clause to fire, and `natural_form` makes that pitch licit where it sounds.

    Corpus, measured 2026-09-22 over 11,794 minor key areas: of 10,763 melodic steps approaching
    the raised 7th from the 6th degree, Bach raises the 6th in **90.2%**. The augmented second is
    a real minority device at 9.8%, so the clause licenses the majority reading and does not
    forbid the other -- an unraised 6th is diatonic and needs no warrant at all."""
    declared: int | None = natural_form(pc=pc, slot=slot)
    if declared is not None:
        return declared
    scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
    lower_neighbour: int = (pc - 1) % _PCS  # lawcheck: L028 pitch-class wrap
    if lower_neighbour != scale[_SUBMEDIANT_INDEX]:
        return None
    leading_tone: int = scale[_LEADING_TONE_INDEX]
    if leading_tone in slot.raised_natural_pcs:
        return lower_neighbour
    if into_slot is not None and leading_tone in into_slot.raised_natural_pcs:
        return lower_neighbour
    return None


def pitch_is_licit(
    pitch: int, slot: HarmonicSlot, into_slot: HarmonicSlot | None = None,
) -> bool:
    """A pitch licensed by its slot's HARMONIC warrant (amended L007/L010):
    diatonic to the slot's natural scale, a RAISED diatonic the slot requires
    (raised_natural_pcs), or the melodic-minor 6th in a slot that raises the 7th --
    or, with *into_slot*, in a line that STEPS INTO a slot that raises it (the last
    two are `licit_raise_of`, which documents the 2026-09-22 amendment).

    **Modal mixture is still a warrant; it is just not a separate channel** (#0360).
    A lowered-7 in C is pitch class 10, which the sharp-only internal reading states
    as a raised A -- the same pitch class, declared the one way the engine declares
    anything. A chromatic the slot did NOT declare is still unlicensed -- the warrant
    licenses what the planner asked for, never chromaticism at large."""
    scale: tuple[int, ...] = natural_scale_pcs(key=slot.local_key)
    pc: int = pitch % _PCS
    if pc in scale:
        return True
    return licit_raise_of(pc=pc, slot=slot, into_slot=into_slot) is not None


def key_contract_licit(*, pitch: int, next_pitch: int | None, tonic_pc: int, mode: str) -> bool:
    """A tone a RETRIEVED Bach gesture may carry in its own key: a tone of one of the key's own scale
    forms (`_KEY_FORMS` -- in minor its raised 6th and 7th), or a chromatic that resolves by SEMITONE
    to *next_pitch*, the next note of its line (Bach's figural chromatic, at any length). None for
    the line's last note, which has nothing to resolve to.

    This is L010's RETRIEVED-GESTURE clause (laws.md; cadence_redesign.md sec 11). The two-voice
    draw certifies a Bach final by it in the final's SOURCE key (`cadence_retrieval`), and the piece
    checker holds the deployed gesture to it again in the piece's key, because the grid over a
    retrieved final is a half-bar functional annotation (`harmonic_planner_cadence`), not the
    harmony the gesture sounds: against the annotation the checker refused 4 of the 178 drawable
    two-voice finals, every refused tone Bach's own (an early dominant's leading tone, a melodic
    6th, a leading tone rising to the final tonic), and 0 under this contract. It stays falsifiable:
    a gesture stamped in the wrong mode is still refused in 104 of the 178 (`tools/research/probe_retrieved_chromatic.py`)."""
    assert mode in _KEY_FORMS, f"key_contract_licit: mode must be one of {sorted(_KEY_FORMS)}, got {mode!r}"
    if (pitch - tonic_pc) % _PCS in _KEY_FORMS[mode]:  # lawcheck: L028 pitch-class wrap
        return True
    return next_pitch is not None and abs(next_pitch - pitch) == _SEMITONE
