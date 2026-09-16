"""Falsifiable checkers for the 9-8 final close (`final_ninth`).

The repair this covers: `CADENCE_SUSPENSION_TYPES` has always accepted "9-8", but no code
path could return it and no template could sound it -- the figure is fixed by the template's
soprano-degree-over-dominant, and no clausula put degree 5 there. `final_ninth` supplies that
geometry and DECLARES its figure, so the spec carries the interval the ear actually gets.

Every property ships with the case it must REJECT:
  * the ninth close lands on 3, and the land_1 form it refuses is shown to make consecutive
    octaves -- the reason a two-voice 9-8 cannot close on the octave;
  * the preparation is REAL (the same sounding pitch carried into the lean -- held by the
    renderer's tie on a strong-beat lean, #0361), not an invented neighbour;
  * the loader rejects a figure outside the accepted set, and a figure declared without a
    suspension to sound it.
"""

from fractions import Fraction
from pathlib import Path

import pytest

from cadence.cadence_grammar import load_final_family, templates_for_metre
from cadence.cadence_template import load_cadence_template
from cadence.cadence_voice_geometry import _insert_suspension
from common.constants import (
    CADENCE_FINAL_FAMILY_PATH,
    CADENCE_SUSPENSION_TYPES,
    CADENCE_TEMPLATES_PATH,
)

_METRE: tuple[int, int] = (4, 4)
# One explicit octave frame for both voices; the geometry under test is the DIATONIC
# distance, which is octave-invariant, so any consistent frame exercises it.
_SOP_OCTAVE: int = 5
_BASS_OCTAVE: int = 3


def _positions(degrees: list[int], octave: int,
               durations: list[Fraction]) -> list[tuple[int, int, Fraction]]:
    return [(octave * 7 + (d - 1), d, dur) for d, dur in zip(degrees, durations)]


def _ninth_positions() -> tuple[list, list]:
    template = load_cadence_template(
        templates_path=CADENCE_TEMPLATES_PATH, name="final_ninth", metre=_METRE,
    )
    sop = _positions(list(template.soprano.degrees), _SOP_OCTAVE,
                     list(template.soprano.durations))
    bass = _positions(list(template.bass.degrees), _BASS_OCTAVE,
                      list(template.bass.durations))
    return sop, bass


# ---------------------------------------------------------------------------
# The geometry: a ninth over the dominant, resolving down onto the octave
# ---------------------------------------------------------------------------


def check_the_ninth_close_sounds_a_ninth_over_the_dominant() -> None:
    """The point of the template: after the split, the leaning pitch stands a NINTH
    (an octave plus one diatonic step, in any octave) above the dominant bass, and
    resolves down one step onto the octave. That is the 9-8 the type name promised."""
    sop, bass = _ninth_positions()
    prepared = _insert_suspension(sop_positions=sop, bass_positions=bass)
    dominant_pos: int = next(pos for pos, degree, _d in bass if degree == 5)
    lean_pos, lean_degree, _ld = prepared[1]
    res_pos, res_degree, _rd = prepared[2]
    assert (lean_pos - dominant_pos) % 7 == 1, (lean_pos, dominant_pos)
    assert (res_pos - dominant_pos) % 7 == 0, (res_pos, dominant_pos)
    assert lean_pos - res_pos == 1, "the ninth must resolve DOWN by one step"
    assert (lean_degree, res_degree) == (6, 5), (lean_degree, res_degree)


def check_the_preparation_is_the_same_pitch_already_sounding() -> None:
    """A real suspension is PREPARED: the leaning pitch already sounds as a consonance
    before it turns dissonant. The template's degree 6 stands a third above the
    subdominant bass, then carries over the dominant (the renderer ties it there on a
    strong-beat lean, #0361) -- so the lean's pitch equals the preceding note's pitch. It is
    not a neighbour invented at the barline."""
    sop, bass = _ninth_positions()
    prepared = _insert_suspension(sop_positions=sop, bass_positions=bass)
    prep_pos, _pd, _pdur = prepared[0]
    lean_pos, _ld, _ldur = prepared[1]
    assert prep_pos == lean_pos, (prep_pos, lean_pos)
    subdominant_pos: int = next(pos for pos, degree, _d in bass if degree == 4)
    assert (prep_pos - subdominant_pos) % 7 == 2, "the preparation must be a consonant third"


def check_a_land_1_ninth_would_make_consecutive_octaves() -> None:
    """The must-reject, and the reason this close lands on the TENTH. A 9-8 resolves onto
    the octave above the bass, so a soprano continuing 5 -> 1 against the bass's 5 -> 1
    gives octave-to-octave with both voices moving: consecutive octaves. Asserted here so
    the close can never be reduced back onto land_1."""
    _sop, bass = _ninth_positions()
    bad_sop = _positions([6, 5, 1], _SOP_OCTAVE,
                         [Fraction(1, 2), Fraction(1, 2), Fraction(1)])
    prepared = _insert_suspension(sop_positions=bad_sop, bass_positions=bass)
    res_pos, _rd, _rdur = prepared[2]
    final_pos, _fd, _fdur = prepared[3]
    dominant_pos: int = next(pos for pos, degree, _d in bass if degree == 5)
    tonic_pos: int = [pos for pos, degree, _d in bass if degree == 1][-1]
    assert (res_pos - dominant_pos) % 7 == 0, "resolution sits on the octave"
    assert (final_pos - tonic_pos) % 7 == 0, "and the next vertical is an octave too"
    assert res_pos != final_pos and dominant_pos != tonic_pos, "both voices move"

    sop, _b = _ninth_positions()
    good = _insert_suspension(sop_positions=sop, bass_positions=bass)
    good_final_pos, good_final_degree, _gd = good[3]
    assert good_final_degree == 3
    assert (good_final_pos - tonic_pos) % 7 == 2, "a consonant tenth, not an octave"


# ---------------------------------------------------------------------------
# The family registration and the declared figure
# ---------------------------------------------------------------------------


def check_the_ninth_close_is_registered_and_declares_its_figure() -> None:
    """The clausula is drawable as a tenth close and carries the figure it sounds --
    the point of the repair: the spec stops guessing the interval from tension."""
    family = load_final_family(CADENCE_FINAL_FAMILY_PATH)
    ninth = [c for c in family.soprano_by_landing[3] if c.close == "ninth"]
    assert len(ninth) == 1, family.soprano_by_landing[3]
    close = ninth[0]
    assert close.template == "final_ninth"
    assert close.suspension is True
    assert close.figure == "9-8"
    assert close.figure in CADENCE_SUSPENSION_TYPES
    assert "final_ninth" in templates_for_metre(CADENCE_TEMPLATES_PATH, _METRE)


def check_the_legacy_tenth_close_still_declares_nothing() -> None:
    """Additivity: the plain tenth close still declares no figure and draws no suspension, so
    adding the ninth changed nothing it draws. (Its TEMPLATE changed under #0402 -- final_tenth, the
    1-7-1-3 line -- its contract did not.)"""
    family = load_final_family(CADENCE_FINAL_FAMILY_PATH)
    tenth = [c for c in family.soprano_by_landing[3] if c.close == "tenth"]
    assert len(tenth) == 1
    assert tenth[0].figure is None and tenth[0].suspension is False


# ---------------------------------------------------------------------------
# Loader guards -- each rejects a fixture that violates it
# ---------------------------------------------------------------------------


_MINIMAL_FAMILY: str = (
    "soprano_menu:\n"
    "  land_1:\n"
    "    - {close: neighbour, template: final_neighbour, modes: [major, minor],"
    " suspension: true, weight: full}\n"
    "  land_3:\n"
    "    - {close: ninth, template: final_ninth, modes: [major, minor],"
    " suspension: %s, weight: full, figure: %s}\n"
    "bass_menu:\n"
    "  - {close: pd_4_5_1, degrees: [4, 5, 1], self_prepared: true}\n"
    "voicing_weights: {octave: 60, tenth: 40}\n"
    "picardy_major_pct: 55\n"
    "profiles:\n"
    "  authentic: {functions: {authentic: 1}, grand_pct: 15}\n"
)


def check_an_unknown_figure_is_rejected(tmp_path: Path) -> None:
    """A figure outside CADENCE_SUSPENSION_TYPES is a typo or an unimplemented interval;
    either way the ear would not get what the spec claims, so the load refuses."""
    bad = tmp_path / "ff_unknown_figure.yaml"
    bad.write_text(_MINIMAL_FAMILY % ("true", '"6-5"'), encoding="ascii")
    with pytest.raises(AssertionError):
        load_final_family(bad)


def check_a_figure_without_a_suspension_is_rejected(tmp_path: Path) -> None:
    """A declared figure with `suspension: false` is a self-contradiction: nothing is
    spliced, so the announced interval is never sounded. Refused rather than silently
    ignored -- a silently-ignored field is how the 4-3 label came to lie."""
    bad = tmp_path / "ff_figure_no_suspension.yaml"
    bad.write_text(_MINIMAL_FAMILY % ("false", '"9-8"'), encoding="ascii")
    with pytest.raises(AssertionError):
        load_final_family(bad)
