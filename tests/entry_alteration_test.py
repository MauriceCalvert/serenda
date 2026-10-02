# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""A development entry sounds the row's stored alterations in the row's own mode (M3c.3, operator ruling 2026-10-02).

Falsifiers: the same-mode entry sounds the stored raise, mapped onto the local key's steps (A minor's raised 7 is
E minor's raised 7); an entry in a key of the other mode REJECTS it (bare local degrees); a diatonic row is
untouched; and the emitter refuses an alteration that does not align with the line.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_pair
from entry.entry_alteration import in_mode_alteration, unaltered
from entry.entry_renderer_treatments import _emit_line

_Q: Fraction = Fraction(1, 4)
# An A-minor row whose third note is the raised leading tone (degree 7 sounded a semitone up).
_ROW = replace(a_pair(home_key="Am", subject_degrees=[1, 2, 7, 1], subject_pitch_levels=[0, 1, -1, 0]),
               subject_alteration=[0, 0, 1, 0])


def _midis(key: str, alteration: list[int] | None) -> list[int]:
    return [m for _o, _d, _g, m in _emit_line(degrees=[1, 2, 7, 1], durations=[_Q] * 4, octaves=[4, 4, 3, 4],
                                               key=key, start=Fraction(0), end=Fraction(1), alteration=alteration)]


def check_a_same_mode_entry_sounds_the_stored_raise_on_the_local_steps() -> None:
    """E minor entry of an A-minor row: the raised 7 is D# (the local key's 7 raised), not D."""
    alteration = in_mode_alteration(home_key=_ROW.home_key, local_key="Em", alteration=_ROW.subject_alteration)
    assert alteration == [0, 0, 1, 0], alteration
    bare, sounded = _midis("Em", None), _midis("Em", alteration)
    assert sounded[2] == bare[2] + 1 and sounded[2] % 12 == 3, ("D# expected", bare, sounded)
    assert [s for i, s in enumerate(sounded) if i != 2] == [b for i, b in enumerate(bare) if i != 2]


def check_an_other_mode_entry_takes_the_local_degrees() -> None:
    """REJECT: a C-major (relative major) entry of the A-minor row sounds bare C-major degrees -- no stored raise."""
    assert in_mode_alteration(home_key=_ROW.home_key, local_key="C", alteration=_ROW.subject_alteration) is None
    assert in_mode_alteration(home_key="C", local_key="Am", alteration=[0, 1, 0, 0]) is None


def check_a_diatonic_row_is_untouched() -> None:
    """A row with no stored alteration emits exactly as before, in any key."""
    assert in_mode_alteration(home_key="Am", local_key="Dm", alteration=None) is None
    assert _midis("Dm", None) == _midis("Dm", [0, 0, 0, 0])


def check_a_misaligned_alteration_is_refused() -> None:
    """REJECT: an alteration is per note of the line it colours."""
    with pytest.raises(AssertionError, match="alteration length"):
        _midis("Em", [0, 1])


def check_an_overhang_past_the_owned_bars_takes_the_bare_degree() -> None:
    """M3c.3 rev 3: inside the owned bars the row's raise; at or past the owned end the bare pitch (the next span's
    harmony spells it). REJECT two renders that do not align note for note."""
    from entry.entry_renderer import _row_spelling_owned
    altered = {0: [(Fraction(0), _Q, 7, 68), (Fraction(1), _Q, 7, 80)]}
    bare = {0: [(Fraction(0), _Q, 7, 67), (Fraction(1), _Q, 7, 79)]}
    assert _row_spelling_owned(altered=altered, bare=bare, owned_end=Fraction(1)) == {
        0: [(Fraction(0), _Q, 7, 68), (Fraction(1), _Q, 7, 79)]}
    with pytest.raises(AssertionError, match="align note for note"):
        _row_spelling_owned(altered=altered, bare={0: bare[0][:1]}, owned_end=Fraction(1))


def check_the_unaltered_frame_drops_every_stored_alteration() -> None:
    """M3c.3 (b): the plan's frame is the row on its bare degrees -- every line's alteration gone, nothing else."""
    row = replace(_ROW, cs1_alteration=[0] * len(_ROW.cs1_degrees))
    bare = unaltered(row)
    assert (bare.subject_alteration, bare.cs1_alteration, bare.cs2_alteration) == (None, None, None)
    assert replace(bare, subject_alteration=row.subject_alteration, cs1_alteration=row.cs1_alteration) == row
