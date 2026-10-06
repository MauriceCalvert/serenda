"""H2, the plan-fidelity spelling check (``weave.weave_fidelity_spelling``; plan_fidelity_spec.md S6 row [27]).

Every surface here is hand-laid in MIDI from one one-bar slot (E008): the engine's spelling is called only by the
check under test, on the drawn notes the record holds. A must-reject is ONE mutation of its admit.
"""
from fractions import Fraction

from checker.woven_fidelity_types import BreachStatus, FidelityBreach, FidelityInput
from common.domain import HarmonicSlot, Note
from common.domain_deviation import Deviation
from common.domain_realisation import BodyNote, EditKind, EntryOwner, NoteEdit
from common.domain_realisation_entry import BlockSpelling, WovenRecord
from common.testing.dto_builders import a_entry_spec, a_grid, a_pair, a_plan, a_slot
from tests.woven_surface_fixture import fidelity_input, moved, mutated, without
from weave.weave_fidelity_spelling import spelling_breaches

Q: Fraction = Fraction(1, 4)
# The slots: an A-minor V that raises G (its leading tone a chord tone), an A-minor i whose G raise is declared by a
# forward approach (the raise NOT a chord tone, so a falling G keeps its natural form), and a C slot raising F with
# no F# in its chord (the W3 approach's first half: the speller's descent clause and OD-3's suppression both live).
_AM_V: HarmonicSlot = a_slot(local_key="Am", function="D", numeral="V", root_pc=4, chord_pcs=frozenset({4, 8, 11}),
                             raised_natural_pcs=frozenset({7}))
_AM_I: HarmonicSlot = a_slot(local_key="Am", numeral="i", root_pc=9, chord_pcs=frozenset({9, 0, 4}),
                             raised_natural_pcs=frozenset({7}))
_C_APPROACH: HarmonicSlot = a_slot(local_key="C", numeral="vi", root_pc=9, chord_pcs=frozenset({9, 0, 4}),
                                   raised_natural_pcs=frozenset({5}))


def _drawn(voice: int, onset: Fraction, pitch: int, key: str) -> BodyNote:
    return BodyNote(voice=voice, onset=onset, pitch=pitch, duration=Q, degree=1, local_key=key, role="S", ficta=0,
                    owner=EntryOwner(bar=1))


def _note(voice: int, onset: Fraction, pitch: int, key: str) -> Note:
    return Note(pitch=pitch, onset=onset, duration=Q, voice=voice, degree=1, local_key=key)


def _piece(slot: HarmonicSlot, blocks: list[list[tuple[int, Fraction, int]]], sounding: list[tuple[int, Fraction, int]],
           edits: tuple[NoteEdit, ...] = ()) -> FidelityInput:
    """One bar over *slot*: each block's notes as DRAWN (voice, onset, pitch), and the final notes *sounding*."""
    plan = a_plan(voice_count=2, total_bars=1, entries=[a_entry_spec(local_key=slot.local_key)], cadences=[],
                  harmonic_grid=a_grid(slots=(slot,)))
    spellings = tuple(BlockSpelling(start=Fraction(0), end=Fraction(1),
                                    pre=tuple(_drawn(v, o, p, slot.local_key) for v, o, p in block)) for block in blocks)
    record = WovenRecord(entries=(), stamps=(), episodes=(), edits=edits, spellings=spellings, body=())
    return fidelity_input(plan=plan, pair=a_pair(), notes=[_note(v, o, p, slot.local_key) for v, o, p in sounding],
                          record=record)


# The Am V figure E4 G4 A4, drawn natural; the engine raises the rising G: E4 G#4 A4.
_DRAWN_V: list[tuple[int, Fraction, int]] = [(0, Fraction(0), 64), (0, Q, 67), (0, 2 * Q, 69)]
_RAISED_V: list[tuple[int, Fraction, int]] = [(0, Fraction(0), 64), (0, Q, 68), (0, 2 * Q, 69)]


def _faithful_v() -> FidelityInput:
    return _piece(_AM_V, [_DRAWN_V], _RAISED_V)


def _of(found: list[FidelityBreach], member: Deviation | None) -> list[FidelityBreach]:
    return [b for b in found if b.member == member]


def check_a_v_slot_sounding_its_leading_tone_is_admitted() -> None:
    assert spelling_breaches(_faithful_v()) == []


def check_a_final_pitch_respelled_after_the_weave_is_unrecorded() -> None:
    inp = _faithful_v()
    found = spelling_breaches(mutated(inp, notes=moved(inp.notes, 0, Q, pitch=67)))
    survival = _of(found, None)
    assert [(b.fact, b.status, b.part, b.bar) for b in survival] == [("H2", BreachStatus.UNRECORDED, 0, 1)], found
    assert "re-spelled after the weave" in survival[0].detail


def check_an_am_v_slot_sounding_e_g_a_and_no_g_sharp_is_leading_tone_dropped() -> None:
    """A minor dominant's leading tone dropped: his R23 makes it UNLAWFUL (the weave's gate refuses it)."""
    found = spelling_breaches(_piece(_AM_V, [], [(v, o, 67 if o == Q else p) for v, o, p in _RAISED_V]))
    assert [(b.fact, b.member, b.status, b.bar) for b in found] == [
        ("H2", Deviation.LEADING_TONE_DROPPED, BreachStatus.UNLAWFUL, 1)], found
    assert "pc 7" in found[0].detail and "pc 8 never" in found[0].detail


def check_an_octave_admitted_only_where_a_lift_is_recorded() -> None:
    lifted = [(v, o, p + 12 if o == Q else p) for v, o, p in _RAISED_V]
    lift = NoteEdit(0, Q, EditKind.LIFT, (68, Q), (80, Q))
    assert spelling_breaches(_piece(_AM_V, [_DRAWN_V], lifted, edits=(lift,))) == []
    unrecorded = spelling_breaches(_piece(_AM_V, [_DRAWN_V], lifted))
    assert [(b.member, b.status) for b in unrecorded] == [(None, BreachStatus.UNRECORDED)], unrecorded


def check_a_recorded_drop_owes_no_sound() -> None:
    drop = NoteEdit(0, Q, EditKind.SILENCE_DROP, (68, Q), None)
    sounding = [(n.voice, n.onset, n.pitch) for n in without(_faithful_v().notes, 0, Q)]
    assert spelling_breaches(_piece(_AM_V, [_DRAWN_V], sounding, edits=(drop,))) == []


def check_the_suppression_path_leaving_no_raise_is_slot_raise_dropped_and_survives() -> None:
    """OD-3: the bass's falling F3 -> E3 keeps its natural (the raise is no chord tone), and that natural suppresses the
    treble's rising F#4: the engine itself sounds no F# in the slot. The re-run agrees (no survival breach); the slot
    rule reports the dropped raise."""
    drawn = [(0, Fraction(0), 65), (0, Q, 67), (1, Fraction(0), 53), (1, Q, 52)]
    found = spelling_breaches(_piece(_C_APPROACH, [drawn], drawn))
    assert [(b.member, b.status) for b in found] == [(Deviation.SLOT_RAISE_DROPPED, BreachStatus.PENDING)], found
    assert "pc 5" in found[0].detail


def check_a_descent_natural_beside_a_sounding_raise_is_admitted() -> None:
    """The melodic minor's natural in descent (G3 -> F3, which ``sounded`` itself keeps natural) in one block, while
    another block's rising G#4 sounds in the same slot: the raise sounds, so the slot passes."""
    rising, falling = [(0, Fraction(0), 67), (0, Q, 69)], [(1, Fraction(0), 55), (1, Q, 53)]
    sounding = [(0, Fraction(0), 68), (0, Q, 69), (1, Fraction(0), 55), (1, Q, 53)]
    assert spelling_breaches(_piece(_AM_I, [rising, falling], sounding)) == []
    mutated = [(v, o, 67 if (v, o) == (0, Fraction(0)) else p) for v, o, p in sounding]
    found = spelling_breaches(_piece(_AM_I, [rising, falling], mutated))
    assert {(b.member, b.status) for b in found} == {
        (None, BreachStatus.UNRECORDED), (Deviation.SLOT_RAISE_DROPPED, BreachStatus.PENDING)}, found
