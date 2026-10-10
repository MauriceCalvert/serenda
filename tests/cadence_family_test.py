"""Falsifiable checkers for the cadence-redesign family engine (E007/E008).

Every rule the redesign adds ships with a fixture it MUST reject
(docs/Tier3_Design/cadence_redesign.md sec 7.8; validators must be falsifiable):

  * the loader guards (a final family with no 1-7-1 neighbour; a weight table whose
    interior offers a full/grand stop),
  * the D017 interior-weight cap in validate_cadence_invariants,
  * the family draw's genre-legality (authentic-only never draws half/Phrygian;
    Phrygian falls back in major; interiors are always light),
  * the minor Picardy renderer (a minor tenth final with third_quality=major sounds a
    MAJOR third -- raised ONCE, on the grid path and the pre-grid path alike, #0387),
  * the drawn-third postcondition (a doubled or missing raise is rejected), and
  * determinism (A005: one variant -> one draw).
"""

from dataclasses import replace
from fractions import Fraction

import pytest

from cadence.cadence_grammar import (
    load_final_family,
    load_weight_model,
    templates_for_metre,
)
from cadence.cadence_renderer import render_cadence
from cadence.cadence_interior_draw import draw_interior
from cadence.cadence_select import CadenceDraw, draw_final
from cadence.cadence_voice_geometry import _assert_drawn_third
from common.constants import (
    CADENCE_FINAL_FAMILY_PATH,
    CADENCE_INTERIOR_WEIGHTS,
    CADENCE_TEMPLATES_PATH,
    CADENCE_WEIGHT_PATH,
    _ROOT,
)
from common.domain import CadenceSpec, HarmonicGrid
from planner.harmonic_planner_cadence import _cadence_bar_protos
from planner.harmonic_planner_resolve import resolve_protos
from planner.plan_invariants import validate_cadence_invariants

_FAMILY = load_final_family(CADENCE_FINAL_FAMILY_PATH)
_WEIGHT = load_weight_model(CADENCE_WEIGHT_PATH)
_AVAIL_44 = templates_for_metre(CADENCE_TEMPLATES_PATH, (4, 4))


# ---------------------------------------------------------------------------
# Loader guards -- each rejects a fixture that violates it
# ---------------------------------------------------------------------------


def check_final_family_missing_neighbour_rejected(tmp_path) -> None:
    """sec 7.8: the land_1 menu must offer the 1-7-1 neighbour (the commonest Bach
    close) -- a family that drops it is rejected at load."""
    bad = tmp_path / "ff.yaml"
    bad.write_text(
        "soprano_menu:\n"
        "  land_1:\n"
        "    - {close: turn, template: cadenza_finale, modes: [major, minor], suspension: true, weight: full}\n"
        "  land_3:\n"
        "    - {close: tenth, template: final_tenth, modes: [major, minor], suspension: false, weight: full}\n"
        "bass_menu:\n"
        "  - {close: pd_4_5_1, degrees: [4, 5, 1], self_prepared: true}\n"
        "voicing_weights: {octave: 60, tenth: 40}\n"
        "picardy_major_pct: 55\n"
        "profiles:\n"
        "  authentic: {functions: {authentic: 1}, grand_pct: 15}\n",
        encoding="ascii",
    )
    with pytest.raises(AssertionError):
        load_final_family(bad)


def check_weight_interior_offering_full_rejected(tmp_path) -> None:
    """sec 6.3/7.1: an interior slot that offers a full/grand weight is rejected at
    load -- the mechanical half of the D017 cap."""
    bad = tmp_path / "w.yaml"
    bad.write_text(
        "order: [comma, light, full, grand]\n"
        "gesture:\n"
        "  comma:  {max_bars: 1}\n"
        "  light:  {max_bars: 1}\n"
        "  full:   {max_bars: 2, suspension: true, trill: true, hemiola: true, downbeat_landing: true}\n"
        "  grand:  {max_bars: 3, trill: true, hemiola: true, downbeat_landing: true}\n"
        "by_slot:\n"
        "  final:    [full, grand]\n"
        "  span-end: [comma, full]\n",   # <-- interior offering `full`
        encoding="ascii",
    )
    with pytest.raises(AssertionError):
        load_weight_model(bad)


# ---------------------------------------------------------------------------
# D017 interior-weight cap in the plan invariants
# ---------------------------------------------------------------------------


def _final_octave_spec() -> CadenceSpec:
    return CadenceSpec(
        bar=16, cadence_type="PAC", local_key="C", suspension=None, bars=2,
        octaves={0: [4, 4, 4], 1: [3, 3, 3]}, template="final_neighbour",
        slot="final", weight="full", soprano_close="neighbour", voicing="octave",
    )


def check_interior_full_weight_rejected() -> None:
    """An interior cadence carrying a full weight is a D017 violation."""
    interior_full = CadenceSpec(
        bar=8, cadence_type="PAC", local_key="C", suspension=None, bars=2,
        octaves={0: [4, 4], 1: [3, 3]}, template="cadenza_composta",
        slot="span-end", weight="full",
    )
    with pytest.raises(ValueError):
        validate_cadence_invariants([interior_full, _final_octave_spec()])


def check_interior_comma_weight_accepted() -> None:
    """A 1-bar comma interior is legal (the light medial the redesign wants)."""
    interior_comma = CadenceSpec(
        bar=8, cadence_type="PAC", local_key="G", suspension=None, bars=1,
        octaves={0: [4, 4], 1: [3, 3]}, template="comma",
        slot="double-bar", weight="comma",
    )
    validate_cadence_invariants([interior_comma, _final_octave_spec()])  # no raise


# ---------------------------------------------------------------------------
# Family-draw genre legality (the selector cannot smuggle an illegal final)
# ---------------------------------------------------------------------------


def check_authentic_profile_is_always_authentic() -> None:
    for mode in ("major", "minor"):
        for v in range(1500):
            d = draw_final(
                family=_FAMILY, weight_model=_WEIGHT, profile_name="authentic",
                mode=mode, available=_AVAIL_44, variant=v,
            )
            assert d.cadence_type in ("PAC", "IAC"), (mode, v, d)


def check_phrygian_never_drawn_in_major() -> None:
    for v in range(1500):
        d = draw_final(
            family=_FAMILY, weight_model=_WEIGHT, profile_name="attacca_phrygian",
            mode="major", available=_AVAIL_44, variant=v,
        )
        assert d.cadence_type != "PHRYGIAN", (v, d)


def check_phrygian_reachable_in_minor() -> None:
    seen = {
        draw_final(
            family=_FAMILY, weight_model=_WEIGHT, profile_name="attacca_phrygian",
            mode="minor", available=_AVAIL_44, variant=v,
        ).cadence_type
        for v in range(1500)
    }
    assert "PHRYGIAN" in seen and "PAC" in seen


def check_interior_always_light() -> None:
    for slot in ("double-bar", "span-end", "phrase-antecedent", "phrase-extension"):
        for v in range(400):
            d = draw_interior(weight_model=_WEIGHT, slot=slot, available=_AVAIL_44, variant=v)
            assert d.weight in CADENCE_INTERIOR_WEIGHTS, (slot, v, d)


def check_grande_only_where_available() -> None:
    """The grand flourish is never drawn in a metre without a grande template."""
    avail_38 = templates_for_metre(CADENCE_TEMPLATES_PATH, (3, 8))
    assert "cadenza_grande" not in avail_38
    for v in range(2000):
        d = draw_final(
            family=_FAMILY, weight_model=_WEIGHT, profile_name="grand",
            mode="major", available=avail_38, variant=v,
        )
        assert d.template != "cadenza_grande", (v, d)


def check_draw_is_deterministic() -> None:
    """A005: one variant, one draw (replayed identically in the executor)."""
    for v in (7, 42, 1000, 999_983):
        a = draw_final(family=_FAMILY, weight_model=_WEIGHT, profile_name="authentic",
                       mode="minor", available=_AVAIL_44, variant=v)
        b = draw_final(family=_FAMILY, weight_model=_WEIGHT, profile_name="authentic",
                       mode="minor", available=_AVAIL_44, variant=v)
        assert a == b and isinstance(a, CadenceDraw)


# ---------------------------------------------------------------------------
# The minor Picardy renderer (sec 7.4)
# ---------------------------------------------------------------------------


# One soprano octave per template note: final_tenth's 7 sits a step BELOW its tonic (#0402).
_TENTH_OCTAVES: list[int] = [5, 4, 5, 5]
_SOPRANO_OCTAVES: dict[str, list[int]] = {"final_tenth": _TENTH_OCTAVES, "final_ninth": [5, 5, 5]}


def _tenth_spec(third: str) -> CadenceSpec:
    # The tenth close: final_tenth, soprano 1-7-1-3 (#0402), so the last soprano note is the
    # tonic third (the renderer's IAC substitution is a no-op on it).
    return CadenceSpec(
        bar=2, cadence_type="IAC", local_key="Am", suspension=None, bars=2,
        octaves={0: _TENTH_OCTAVES, 1: [3, 3, 3]}, template="final_tenth",
        slot="final", weight="full", soprano_close="tenth", voicing="tenth",
        third_quality=third,
    )


def _last_soprano(notes) -> object:
    sop = sorted((n for n in notes if n.voice == 0), key=lambda n: n.onset)
    return sop[-1]


def check_picardy_raises_the_minor_third() -> None:
    maj = render_cadence(spec=_tenth_spec("major"), metre=(4, 4),
                         templates_path=CADENCE_TEMPLATES_PATH, harmonic_grid=None)
    mnr = render_cadence(spec=_tenth_spec("minor"), metre=(4, 4),
                         templates_path=CADENCE_TEMPLATES_PATH, harmonic_grid=None)
    lm, ln = _last_soprano(maj), _last_soprano(mnr)
    assert lm.degree == 3 and ln.degree == 3
    # C (minor third of A) -> C# (Picardy): a one-semitone raise, pc 0 -> pc 1.
    assert lm.pitch - ln.pitch == 1
    assert ln.pitch % 12 == 0 and lm.pitch % 12 == 1


def check_picardy_noop_in_major() -> None:
    """A major-key final is untouched by the Picardy rule (no third to raise)."""
    spec = CadenceSpec(
        bar=2, cadence_type="IAC", local_key="C", suspension=None, bars=2,
        octaves={0: _TENTH_OCTAVES, 1: [3, 3, 3]}, template="final_tenth",
        slot="final", weight="full", soprano_close="tenth", voicing="tenth",
        third_quality="major",
    )
    notes = render_cadence(spec=spec, metre=(4, 4),
                           templates_path=CADENCE_TEMPLATES_PATH, harmonic_grid=None)
    last = _last_soprano(notes)
    # E is the diatonic (major) third of C; it is not raised.
    assert last.degree == 3 and last.pitch % 12 == 4


# ---------------------------------------------------------------------------
# One raise per render path (#0387): the grid spells the Picardy third, nothing adds to it
# ---------------------------------------------------------------------------

_A_MINOR_TONIC_PC: int = 9


def _picardy_close(template: str, suspension: str | None) -> CadenceSpec:
    """A minor Picardy tenth close as the family draws it: IAC, voicing tenth, third major."""
    return CadenceSpec(
        bar=2, cadence_type="IAC", local_key="Am", suspension=suspension, bars=2,
        octaves={0: _SOPRANO_OCTAVES[template], 1: [3, 3, 3]}, template=template,
        slot="final", weight="full", soprano_close="tenth", voicing="tenth",
        third_quality="major",
    )


def _close_grid(spec: CadenceSpec, metre: tuple[int, int]) -> HarmonicGrid:
    """The harmonic planner's own slots for the close's bars -- the grid the driver path spells
    the stamp against, Picardy major tonic slot included."""
    protos = [p for b in range(spec.bar - spec.bars + 1, spec.bar + 1)
              for p in _cadence_bar_protos(bar=b, cadence=spec, metre=metre)]
    return HarmonicGrid(slots=tuple(resolve_protos(protos=protos)))


@pytest.mark.parametrize("metre", [(4, 4), (3, 4)])
@pytest.mark.parametrize(
    ("template", "suspension"), [("final_tenth", None), ("final_ninth", "9-8")])
def check_picardy_on_the_grid_sounds_the_major_third(
    metre: tuple[int, int], template: str, suspension: str | None,
) -> None:
    """#0387 regression: spelled against the planner's grid (the driver path), both Picardy tenth
    closes end on the MAJOR third -- C# over A, four semitones -- never D, the fourth above the
    bass a second post-spelling raise sounded."""
    spec = _picardy_close(template=template, suspension=suspension)
    notes = render_cadence(spec=spec, metre=metre, templates_path=CADENCE_TEMPLATES_PATH,
                           harmonic_grid=_close_grid(spec=spec, metre=metre))
    last = _last_soprano(notes)
    assert last.degree == 3
    assert (last.pitch - _A_MINOR_TONIC_PC) % 12 == 4, (template, metre, last.pitch)


def check_picardy_grid_and_pre_grid_paths_agree() -> None:
    """The grid (the planner's major tonic slot) and the pre-grid rule land the SAME pitch:
    each path raises exactly once."""
    spec = _picardy_close(template="final_tenth", suspension=None)
    on_grid = _last_soprano(render_cadence(
        spec=spec, metre=(4, 4), templates_path=CADENCE_TEMPLATES_PATH,
        harmonic_grid=_close_grid(spec=spec, metre=(4, 4))))
    no_grid = _last_soprano(render_cadence(
        spec=spec, metre=(4, 4), templates_path=CADENCE_TEMPLATES_PATH, harmonic_grid=None))
    assert on_grid.pitch == no_grid.pitch


def _tenth_line() -> list[tuple[Fraction, int, int, Fraction]]:
    """A 1-7-1-3 soprano line (final_tenth, #0402) as (onset, natural midi, degree, duration); the
    postcondition reads only the final degree and the spelled pitches."""
    return [(Fraction(0), 81, 1, Fraction(1, 2)), (Fraction(1, 2), 79, 7, Fraction(1, 2)),
            (Fraction(1), 81, 1, Fraction(1, 2)), (Fraction(3, 2), 84, 3, Fraction(1, 2))]


def check_drawn_third_rejects_a_doubled_picardy_raise() -> None:
    """MUST REJECT the #0387 surface: a minor Picardy close whose final soprano sounds D over A
    (five semitones, a fourth) -- the grid's raise plus a second one."""
    with pytest.raises(AssertionError, match="#0387"):
        _assert_drawn_third(spec=_picardy_close(template="final_tenth", suspension=None),
                            sop_raw=_tenth_line(), sop_pitches=[81, 80, 81, 86],
                            root_pc=_A_MINOR_TONIC_PC)


def check_drawn_third_rejects_a_missing_picardy_raise() -> None:
    """MUST REJECT: a Picardy close that sounds the minor third it was drawn to raise."""
    with pytest.raises(AssertionError, match="#0387"):
        _assert_drawn_third(spec=_picardy_close(template="final_tenth", suspension=None),
                            sop_raw=_tenth_line(), sop_pitches=[81, 80, 81, 84],
                            root_pc=_A_MINOR_TONIC_PC)


def check_drawn_third_holds_a_correct_picardy_close() -> None:
    """HOLDS: C# over A, the major third raised once."""
    _assert_drawn_third(spec=_picardy_close(template="final_tenth", suspension=None),
                        sop_raw=_tenth_line(), sop_pitches=[81, 80, 81, 85],
                        root_pc=_A_MINOR_TONIC_PC)


def check_drawn_third_minor_holds_natural_and_rejects_raised() -> None:
    """A minor-third tenth holds its natural third and rejects a raised one."""
    minor = replace(_picardy_close(template="final_tenth", suspension=None),
                    third_quality="minor")
    _assert_drawn_third(spec=minor, sop_raw=_tenth_line(), sop_pitches=[81, 80, 81, 84],
                        root_pc=_A_MINOR_TONIC_PC)
    with pytest.raises(AssertionError, match="#0387"):
        _assert_drawn_third(spec=minor, sop_raw=_tenth_line(), sop_pitches=[81, 80, 81, 85],
                            root_pc=_A_MINOR_TONIC_PC)


def check_drawn_third_rejects_a_third_without_a_tenth_landing() -> None:
    """MUST REJECT: a spec carrying a third_quality whose soprano lands on the tonic, not 3."""
    line = _tenth_line()
    line[-1] = (Fraction(3, 2), 81, 1, Fraction(1, 2))
    with pytest.raises(AssertionError, match="degree 3"):
        _assert_drawn_third(spec=_picardy_close(template="final_tenth", suspension=None),
                            sop_raw=line, sop_pitches=[81, 80, 81, 81], root_pc=_A_MINOR_TONIC_PC)
