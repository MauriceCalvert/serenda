"""Falsifiable checkers for #0393: a cadence's grid states its stamped template's harmonic rhythm.

The harmonic rhythm of a template cadence is authored once, in data/cadences/templates.yaml: the
onsets at which the stamp's bass moves (`bass_harmonic_rhythm`). The harmonic planner starts each
planned harmony there (`harmonic_planner_cadence`), the renderer refuses a grid that splits the stamp
anywhere else (`_assert_grid_states_rhythm`), and a template whose bass cannot carry the harmonies its
cadence plans is refused at grid construction. Each rule ships the fixture it must reject (E007).
"""

from fractions import Fraction

import pytest
import yaml

from cadence.cadence_renderer import render_cadence
from cadence.cadence_retrieval import draw_retrieved_final
from cadence.cadence_template import (
    CadenceTemplate,
    CadenceVoiceLine,
    bass_harmonic_rhythm,
    load_cadence_template,
)
from common.constants import CADENCE_TEMPLATES_PATH
from common.domain import CadenceSpec, HarmonicGrid, Note
from planner.harmonic_planner_cadence import _cadence_bar_protos, cadence_harmony_protos
from planner.harmonic_planner_proto import Proto
from planner.harmonic_planner_resolve import resolve_protos
from theory.grid_harmony import slot_at
from theory.metre import bar_length

_G_SHARP_PC: int = 8                      # the leading tone of A minor
_TYPE_FOR_TEMPLATE: dict[str, str] = {"phrygian_cadence": "PHRYGIAN", "half_cadence": "HC"}


def _every_stamp() -> list[tuple[str, tuple[int, int]]]:
    data: dict = yaml.safe_load(CADENCE_TEMPLATES_PATH.read_text(encoding="ascii"))
    return [(name, (int(m.split("/")[0]), int(m.split("/")[1])))
            for name, by_metre in data.items() for m in by_metre]


def _template(name: str, metre: tuple[int, int]) -> CadenceTemplate:
    return load_cadence_template(templates_path=CADENCE_TEMPLATES_PATH, name=name, metre=metre)


def _tenth_close(third: str) -> CadenceSpec:
    """The minor tenth close as the family draws it: final_tenth (#0402), IAC, no suspension."""
    return CadenceSpec(
        bar=2, cadence_type="IAC", local_key="Am", suspension=None, bars=2,
        octaves={0: [5, 4, 5, 5], 1: [3, 3, 3]}, template="final_tenth",
        slot="final", weight="full", soprano_close="tenth", voicing="tenth", third_quality=third,
    )


def _neighbour_close() -> CadenceSpec:
    """The minor 1-7-1 neighbour as the family draws it for a PERFECT close: PAC, octave voicing."""
    return CadenceSpec(
        bar=2, cadence_type="PAC", local_key="Am", suspension=None, bars=2,
        octaves={0: [5, 4, 5], 1: [3, 3, 3]}, template="final_neighbour",
        slot="final", weight="full", soprano_close="neighbour", voicing="octave",
    )


def _planned_grid(spec: CadenceSpec, metre: tuple[int, int]) -> HarmonicGrid:
    protos: list[Proto] = [p for b in range(spec.bar - spec.bars + 1, spec.bar + 1)
                           for p in _cadence_bar_protos(bar=b, cadence=spec, metre=metre)]
    return HarmonicGrid(slots=tuple(resolve_protos(protos=protos)))


def _soprano(notes: list[Note]) -> list[Note]:
    return sorted((n for n in notes if n.voice == 0), key=lambda n: n.onset)


# ---------------------------------------------------------------------------
# The reading
# ---------------------------------------------------------------------------


def check_the_bass_rhythm_is_where_the_bass_changes_degree() -> None:
    """final_neighbour in 3/4 moves its bass on beat 2 and on the resolution downbeat; composta in 4/4
    re-strikes its dominant across the barline, which is ONE held harmony, not two."""
    assert bass_harmonic_rhythm(template=_template("final_neighbour", (3, 4))) == (
        Fraction(0), Fraction(1, 4), Fraction(3, 4))
    assert bass_harmonic_rhythm(template=_template("cadenza_composta", (4, 4))) == (
        Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 2))


@pytest.mark.parametrize(("name", "metre"), _every_stamp())
def check_every_stamp_s_grid_splits_only_where_its_bass_moves(
    name: str, metre: tuple[int, int],
) -> None:
    """For every template x metre, the planner's cadence slots tile the stamp and start only on a
    bass onset or a barline -- the grid and the stamp state one harmonic rhythm."""
    template: CadenceTemplate = _template(name, metre)
    bl: Fraction = bar_length(metre=metre)
    spec = CadenceSpec(
        bar=template.bars, cadence_type=_TYPE_FOR_TEMPLATE.get(name, "PAC"), local_key="Am",
        suspension=None, bars=template.bars, octaves={}, template=name,
    )
    protos: list[Proto] = [p for b in range(1, template.bars + 1)
                           for p in _cadence_bar_protos(bar=b, cadence=spec, metre=metre)]
    assert protos[0].start == 0 and protos[-1].end == template.bars * bl
    assert all(a.end == b.start for a, b in zip(protos, protos[1:]))
    allowed: set[Fraction] = (set(bass_harmonic_rhythm(template=template))
                              | {k * bl for k in range(template.bars)})
    assert {p.start for p in protos} <= allowed, (name, metre, [str(p.start) for p in protos])


# ---------------------------------------------------------------------------
# The #0393 regression: the leading tone over the template's own dominant
# ---------------------------------------------------------------------------


_EVERY_METRE: list[tuple[int, int]] = [
    (3, 4), (3, 8), (9, 8), (6, 4), (3, 2), (4, 4), (2, 2), (2, 4), (6, 8)]


@pytest.mark.parametrize("metre", _EVERY_METRE)
@pytest.mark.parametrize("third", ["minor", "major"])
def check_the_minor_tenth_close_sounds_its_leading_tone_in_every_metre(
    metre: tuple[int, int], third: str,
) -> None:
    """Spelled against the planner's grid, the unsuspended minor tenth close's soprano 7 is the
    RAISED leading tone in every metre -- in 3/4, 3/8, 9/8, 6/4 and 3/2 the fixed half-bar split put
    it in the pre-dominant slot and left it natural. The resolution downbeat is the tonic: no held
    dominant planned under it."""
    spec: CadenceSpec = _tenth_close(third)
    grid: HarmonicGrid = _planned_grid(spec, metre)
    soprano: list[Note] = _soprano(render_cadence(
        spec=spec, metre=metre, templates_path=CADENCE_TEMPLATES_PATH, harmonic_grid=grid))
    assert [n.degree for n in soprano] == [1, 7, 1, 3]
    assert soprano[1].pitch % 12 == _G_SHARP_PC, (metre, third, soprano[1].pitch)
    downbeat = slot_at(grid=grid, onset=bar_length(metre=metre))
    assert downbeat.function == "T" and downbeat.root_pc == 9


@pytest.mark.parametrize("metre", _EVERY_METRE)
def check_the_minor_final_neighbour_sounds_its_leading_tone_in_every_metre(
    metre: tuple[int, int],
) -> None:
    """The same #0393 regression on the PERFECT 1-7-1 close, which the tenth close no longer
    rides on (#0402): its soprano 7 is the raised leading tone in every metre."""
    spec: CadenceSpec = _neighbour_close()
    grid: HarmonicGrid = _planned_grid(spec, metre)
    soprano: list[Note] = _soprano(render_cadence(
        spec=spec, metre=metre, templates_path=CADENCE_TEMPLATES_PATH, harmonic_grid=grid))
    assert [n.degree for n in soprano] == [1, 7, 1]
    assert soprano[1].pitch % 12 == _G_SHARP_PC, (metre, soprano[1].pitch)


# ---------------------------------------------------------------------------
# Must reject
# ---------------------------------------------------------------------------


def _half_bar_grid(spec: CadenceSpec, metre: tuple[int, int]) -> HarmonicGrid:
    """The pre-#0393 grid of a two-bar full cadence: IV | V at the approach half bar, then the held
    V | I at the resolution half bar."""
    bl: Fraction = bar_length(metre=metre)
    half: Fraction = bl / 2
    shape: list[tuple[Fraction, Fraction, int, bool]] = [
        (Fraction(0), half, 4, False), (half, bl, 5, True),
        (bl, bl + half, 5, True), (bl + half, 2 * bl, 1, False)]
    return HarmonicGrid(slots=tuple(resolve_protos(protos=[
        Proto(start=lo, end=hi, local_key=spec.local_key, root_degree=root, force_dominant=force,
              secondary_target=None, numeral_override=None, is_dominant_prep=False)
        for lo, hi, root, force in shape])))


@pytest.mark.parametrize("metre", [(3, 4), (4, 4)])
def check_a_grid_that_splits_the_stamp_where_its_bass_does_not_move_is_refused(
    metre: tuple[int, int],
) -> None:
    """MUST REJECT the #0393 surface: the tenth close (final_neighbour's bass) spelled against the
    fixed half-bar split. In 3/4 its dominant slot starts at 3/8, off the bass's beat-2 arrival; in
    4/4 the approach agrees, but the held-dominant half starts the tonic at 3/2 under a tonic the
    bass lands at 1."""
    spec: CadenceSpec = _tenth_close("minor")
    with pytest.raises(AssertionError, match="#0393"):
        render_cadence(spec=spec, metre=metre, templates_path=CADENCE_TEMPLATES_PATH,
                       harmonic_grid=_half_bar_grid(spec, metre))


def check_a_bass_too_static_for_the_planned_harmonies_is_refused() -> None:
    """MUST REJECT: a two-bar PAC plans IV V I, so a stamp whose bass holds one degree cannot tell the
    grid where its dominant arrives."""
    drone = CadenceTemplate(
        name="drone", bars=2,
        soprano=CadenceVoiceLine(degrees=(1, 7, 1),
                                 durations=(Fraction(1, 2), Fraction(1, 2), Fraction(1))),
        bass=CadenceVoiceLine(degrees=(1, 1), durations=(Fraction(1), Fraction(1))),
    )
    spec = CadenceSpec(bar=2, cadence_type="PAC", local_key="C", suspension=None, bars=2,
                       octaves={}, template="drone")
    with pytest.raises(AssertionError, match="#0393"):
        cadence_harmony_protos(bar=1, cadence=spec, template=drone, bl=Fraction(1))


def check_a_stamp_of_another_length_is_refused() -> None:
    """MUST REJECT: the grid cannot take a two-bar cadence's rhythm from the one-bar comma."""
    spec = CadenceSpec(bar=2, cadence_type="PAC", local_key="C", suspension=None, bars=2,
                       octaves={}, template="comma")
    with pytest.raises(AssertionError, match="spans"):
        cadence_harmony_protos(bar=1, cadence=spec, template=_template("comma", (4, 4)),
                               bl=Fraction(1))


# ---------------------------------------------------------------------------
# What does not change
# ---------------------------------------------------------------------------


def check_a_retrieved_final_keeps_its_half_bar_annotation() -> None:
    """A retrieved Bach final has no template: its slots stay the functional annotation at every half
    bar, and the template path is never reached."""
    retrieved = draw_retrieved_final(one_body=None, mode="major", metre=(4, 4), subdivision=Fraction(1, 16),
                                     variant=0, voice_count=2, tonic_pc=0, compasses=((29, 89), (29, 89)),
                                     authentic_frame=False)
    spec = CadenceSpec(bar=retrieved.bars, cadence_type="PAC", local_key="C", suspension=None,
                       bars=retrieved.bars, octaves={}, template=None, retrieved=retrieved)
    protos: list[Proto] = [p for b in range(1, retrieved.bars + 1)
                           for p in _cadence_bar_protos(bar=b, cadence=spec, metre=(4, 4))]
    assert [p.start for p in protos] == [Fraction(k, 2) for k in range(2 * retrieved.bars)]


def _minor_final(*, inner_last: int) -> CadenceSpec:
    """A two-bar, three-line retrieved final in D minor (source tonic D, pc 2) whose inner line ends on *inner_last*."""
    from common.constants import CLOSE_ROW_ACTUATOR_VOICES
    from common.domain_cadence import RetrievedFinal
    h = Fraction(1, 2)
    lines = (((Fraction(0), h, 81), (h, h, 79), (Fraction(1), h, 76), (Fraction(3, 2), h, 74)),
             ((Fraction(0), h, 74), (h, h, 74), (Fraction(1), h, 73), (Fraction(3, 2), h, inner_last)),
             ((Fraction(0), h, 50), (h, h, 55), (Fraction(1), h, 57), (Fraction(3, 2), h, 50)))
    final = RetrievedFinal(bwv="t", source_tonic_pc=2, bars=2, lines=lines, line_source=CLOSE_ROW_ACTUATOR_VOICES)
    return CadenceSpec(bar=2, cadence_type="PAC", local_key="Dm", suspension=None, bars=2, octaves={},
                       template=None, retrieved=final)


def check_a_minor_retrieved_final_ending_on_its_major_third_plans_a_picardy_tonic() -> None:
    """Bach's Picardy third in a 3+-voice minor close (F#4 over D) is planned: the resolution half is the major
    tonic, so its raise is declared; a final ending on the minor third keeps the plain tonic (must-not)."""
    picardy = _cadence_bar_protos(bar=2, cadence=_minor_final(inner_last=66), metre=(4, 4))
    minor = _cadence_bar_protos(bar=2, cadence=_minor_final(inner_last=65), metre=(4, 4))
    assert [p.picardy_third for p in picardy] == [False, True]
    assert [p.picardy_third for p in minor] == [False, False]


@pytest.mark.parametrize("metre", [(3, 4), (4, 4), (3, 8), (6, 8), (6, 4), (3, 2)])
def check_the_half_close_plans_the_tonic_its_stamp_opens_on(metre: tuple[int, int]) -> None:
    """MUST REJECT the lone V (the P1 probe, 2026-10-10): every metre's half_cadence sounds bass 1 -> 5 under
    soprano 3 -> 2, and a single V slot owning the bar labelled that tonic onset a dominant -- `unrooted_arrival` at
    every half close. The grid plans I where the stamp opens and V where its bass reaches 5."""
    spec = CadenceSpec(bar=1, cadence_type="HC", local_key="C", suspension=None, bars=1, octaves={},
                       template="half_cadence")
    protos: list[Proto] = _cadence_bar_protos(bar=1, cadence=spec, metre=metre)
    template: CadenceTemplate = _template("half_cadence", metre)
    assert [p.root_degree for p in protos] == [1, 5]
    assert protos[1].start == bass_harmonic_rhythm(template=template)[1]
