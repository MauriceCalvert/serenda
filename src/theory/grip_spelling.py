"""theory.grip_spelling -- a grip tone's sounding pitch: the WINDOW MODE (G3d, `docs/Tier3_Design/scarlatti_grips/
design.md` S3.2).

The lines are spelled by `theory.grid_harmony.spell_lines` (OD-3: one mode per slot, the natural reading
suppressing a raise in the window). A grip tone is spelled AFTER that call, from its finished spelling: it joins the
mode the lines set for its pitch class in the slot window, and it is never anyone's neighbour. It cannot suppress a
line's raise (the lines are the stage's inputs, "additive, never replacing") -- inside the call it would, including
pass 2's ascending-submediant raise, and rewrite the melody. Where no line sounds its pitch class in the window, the
slot's own rule decides: raised iff the slot declares that natural raised. Whether the result is WARRANTED is the
checker's question (`unwarranted_chromatic`), which the grip search asks before choosing a grip (S6.6).
"""
from fractions import Fraction

from common.domain import HarmonicSlot

_PCS: int = 12
# Internal spelling is sharp-only (operator ruling 2026-09-14, #0360): a line note sounds its natural or one
# semitone above it (RAISED), never anything else.
_RAISED: int = 1
_LINE_FORMS: frozenset[int] = frozenset({0, _RAISED})


def grip_pitch(*, natural: int, onset: Fraction, slot: HarmonicSlot,
               window_lines: tuple[tuple[Fraction, int, int], ...]) -> int:
    """The sounding pitch of a grip tone of natural MIDI *natural* at *onset* (window_lines: (onset, natural,
    spelled) of every LINE note, any voice, attacked in *slot*'s window). If some line note of the same natural
    pitch class sounds in the window, the grip takes the form (natural or raised) of the latest such note at or before
    *onset*, else the earliest after it -- the mode in force. Otherwise the slot's own rule: raised iff the pc is in
    raised_natural_pcs. An OCTAVE grip (same natural pc as its own line note) therefore always copies its line."""
    assert slot.start <= onset < slot.end, f"grip onset {onset} outside its slot [{slot.start}, {slot.end})"
    assert all(slot.start <= o < slot.end and spelled - nat in _LINE_FORMS for o, nat, spelled in window_lines), (
        f"window_lines {window_lines} must be line notes attacked in the slot [{slot.start}, {slot.end}), each "
        f"natural or raised one semitone -- the caller passed another window or an unspelled line")
    pc: int = natural % _PCS  # lawcheck: L028 midi -> pitch class
    same: list[tuple[Fraction, int]] = [
        (o, spelled - nat) for o, nat, spelled in window_lines if nat % _PCS == pc  # lawcheck: L028 midi -> pitch class
    ]
    if not same:
        return natural + (_RAISED if pc in slot.raised_natural_pcs else 0)
    before: list[tuple[Fraction, int]] = [s for s in same if s[0] <= onset]
    form: int = max(before, key=lambda s: s[0])[1] if before else min(same, key=lambda s: s[0])[1]
    return natural + form
