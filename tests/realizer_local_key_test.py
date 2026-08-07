"""The realizer stamps `Note.local_key` on every note it mints (finding 0179).

The emitter that MINTS a note sets the key its degree is expressed in; `output.spelling.spell_voice`
READS it and never re-derives it. Every other renderer stamps at its own tail -- `render_figuration`,
the gait span, arioso, melody_core, the surface renderer, the cadence pipeline. The realizer did not,
so a VM-rendered span carried `local_key=None` to the ENGRAVER, whose assert fired long after the
notes were composed and range-guarded. Two of eight prelude seeds died there, and they were exactly
the two whose device walk drew `D.pedal` -- the only device the VM claims.

The guard lives on `realize_emit._keyed`, the one shared emit tail, so a new primitive cannot forget
it. These fixtures pin the contract in both directions (E004): an unkeyed note is stamped with the
span's key, and a note a primitive already keyed is left exactly as it set it.
"""
from fractions import Fraction

from common.domain import FigurationSpec, Note
from realizer.realize_emit import _keyed

_SPEC = FigurationSpec(
    start_bar=1, bars=2, from_key="G", lead_voice=0, progression=(1, 5),
    figure_family="pedal", lead_role="soprano", pedal_degree=5,
)


def _note(pitch: int, local_key: "str | None") -> Note:
    return Note(
        pitch=pitch, onset=Fraction(0), duration=Fraction(1, 16), voice=0, degree=1,
        local_key=local_key,
    )


def check_unkeyed_notes_take_the_spans_key():
    """POS: the whole point -- an unstamped note leaves the tail carrying `spec.from_key`."""
    out = _keyed([_note(67, None), _note(71, None)], _SPEC)
    assert [n.local_key for n in out] == ["G", "G"]


def check_no_note_leaves_the_tail_unkeyed():
    """POS: the engrave-time invariant, stated as the property rather than a value. This is the
    assertion `output.spelling.spell_voice` makes, hoisted to the point of minting."""
    out = _keyed([_note(60, None), _note(64, "D"), _note(67, None)], _SPEC)
    assert all(n.local_key is not None for n in out)


def check_a_note_already_keyed_is_left_alone():
    """NEG: the tail must NOT overwrite a per-note tonicisation a primitive set deliberately --
    exactly `render_figuration`'s contract. A tail that stamped unconditionally would silently
    relabel a chromatic note's frame and mis-spell it."""
    out = _keyed([_note(66, "D"), _note(69, None)], _SPEC)
    assert [n.local_key for n in out] == ["D", "G"]


def check_nothing_else_about_the_note_moves():
    """NEG: the stamp is the ONLY change. A tail that rebuilt a note could silently drop a field;
    pitch, onset, duration, voice and degree must survive identically (D008: emit as-is)."""
    before = _note(67, None)
    after = _keyed([before], _SPEC)[0]
    assert (after.pitch, after.onset, after.duration, after.voice, after.degree) == (
        before.pitch, before.onset, before.duration, before.voice, before.degree,
    )
