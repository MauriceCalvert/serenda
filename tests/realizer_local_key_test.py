"""The realizer stamps `Note.local_key` on every note it mints, with the key that note's degree
was actually expressed in (finding 0179).

`output.spelling.spell_voice` READS the key off the note and never re-derives it, so a note whose
degree and stamped key disagree crashes the engraver. The two voices of a VM span mint their degree
in DIFFERENT keys, so the stamp is per-voice:

  * the RUNNER's degree is a diatonic POSITION in the span frame (`realize_ladder.degree_of_pos`
    over `key_pos_midi(spec.from_key)`) -- keyed `spec.from_key`;
  * the HOLDER voices (walk / follower / companion) mint their degree with
    `degree_in_key(pitch, slot.local_key)` -- the GRID SLOT's key -- so at a key-area seam inside a
    span (`slot.local_key != spec.from_key`) they must be stamped with the SLOT key, not the frame.
    A blanket `from_key` stamp put the holder's degree in the wrong key and the engraver's
    consistency assert fired (0179); it only surfaced once the harmonic journey moved a span across
    a seam.

These fixtures pin the contract in both directions (E004). The rejecting fixture for the seam check
is the old blanket `from_key` stamp: it would label the holder 'G' where its degree is in 'D'.
"""
from fractions import Fraction

from common.domain import FigurationSpec, Note
from common.testing.dto_builders import a_grid, a_slot
from realizer.realize_emit import _keyed

_SPEC = FigurationSpec(
    start_bar=1, bars=2, from_key="G", lead_voice=0, progression=(1, 5),
    figure_family="pedal", lead_role="soprano", pedal_degree=5,
)

# A two-bar grid with a key-area SEAM at bar 2: bar 1 is in the span frame G, bar 2 tonicises D.
_GRID = a_grid(slots=(
    a_slot(start=Fraction(0), end=Fraction(1), local_key="G"),
    a_slot(start=Fraction(1), end=Fraction(2), local_key="D"),
))
_BAR = Fraction(1)
_HOLDER = 1


def _note(pitch: int, local_key: "str | None", *, voice: int = 0,
          onset: Fraction = Fraction(0)) -> Note:
    return Note(
        pitch=pitch, onset=onset, duration=Fraction(1, 16), voice=voice, degree=1,
        local_key=local_key,
    )


def _key(notes: list[Note]) -> list[Note]:
    return _keyed(notes, _SPEC, harmonic_grid=_GRID, bar_length=_BAR, holder_voice=_HOLDER)


def check_a_runner_note_takes_the_span_frame_key():
    """POS: the runner's degree is a frame position, so an unstamped runner note (voice != holder)
    leaves the tail carrying `spec.from_key` -- the behaviour every non-seam span already had."""
    out = _key([_note(67, None), _note(71, None)])
    assert [n.local_key for n in out] == ["G", "G"]


def check_a_holder_note_at_a_seam_takes_the_SLOT_key_not_the_frame():
    """POS + the whole fix: a holder note in bar 2, whose slot tonicises D, is stamped 'D' -- the
    key its degree was read in -- NOT the span frame 'G'. REJECTS the old blanket `from_key` stamp,
    which mislabels it 'G' and crashes the engraver (0179)."""
    out = _key([_note(62, None, voice=_HOLDER, onset=Fraction(1))])
    assert [n.local_key for n in out] == ["D"], "the holder must take its slot's key at a seam"


def check_a_holder_note_where_frame_equals_slot_is_unchanged():
    """POS: where no seam falls in the span (bar 1's slot IS the frame G), the holder stamp equals
    the frame -- so every non-seam span is byte-identical to the old blanket stamp."""
    out = _key([_note(67, None, voice=_HOLDER, onset=Fraction(0))])
    assert [n.local_key for n in out] == ["G"]


def check_no_note_leaves_the_tail_unkeyed():
    """POS: the engrave-time invariant -- no note reaches the speller unkeyed."""
    out = _key([_note(60, None), _note(64, "D"), _note(67, None, voice=_HOLDER, onset=Fraction(1))])
    assert all(n.local_key is not None for n in out)


def check_a_note_already_keyed_is_left_alone():
    """NEG: the tail must NOT overwrite a per-note tonicisation a primitive set deliberately. A tail
    that stamped unconditionally would silently relabel a chromatic note's frame and mis-spell it."""
    out = _key([_note(66, "D"), _note(69, None)])
    assert [n.local_key for n in out] == ["D", "G"]


def check_nothing_else_about_the_note_moves():
    """NEG: the stamp is the ONLY change. Pitch, onset, duration, voice and degree survive
    identically (D008: emit as-is)."""
    before = _note(67, None)
    after = _key([before])[0]
    assert (after.pitch, after.onset, after.duration, after.voice, after.degree) == (
        before.pitch, before.onset, before.duration, before.voice, before.degree,
    )
