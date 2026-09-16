"""Falsifiable checkers for the tenth close (`final_tenth`, finding #0402).

The repair this covers: the imperfect final reused `final_neighbour` (soprano 1-7-1) and the
renderer's IAC path swapped its last 1 for a 3, so the leading tone was always LEFT BY A LEAP --
a diminished fourth under a minor third, a perfect fourth under a Picardy one. Bach's two-voice
writing never leaps a raised 7 into a minor third (0 of 85 third-arrivals, final and interior);
where he sounds a 7 before a third he resolves it to 1 first. `final_tenth` does that: soprano
1-7-1-3 over the neighbour's own 4-5-1 bass.

Every property ships with the surface it must REJECT:
  * the leading tone resolves up a semitone to the tonic -- and the pre-#0402 render (final_neighbour
    as an IAC) is shown to leave it by a fourth;
  * every vertical is consonant -- and a soprano sounding a fourth over the tonic is refused;
  * no perfect interval is approached in parallel -- and the refuted bespoke 1-2-3 soprano, which
    fifths the bass 4 -> 5 (`final_family.yaml` land_3), is refused;
  * the cadential trill cannot reach the close -- its penultimate soprano note is the resolution
    over the TONIC, and the trill sign is anchored on the penultimate note; the PAC-only gate is
    shown to be what keeps it out.
"""

from dataclasses import replace
from fractions import Fraction

import pytest
import yaml

from cadence.cadence_grammar import load_final_family, load_weight_model, templates_for_metre
from cadence.cadence_renderer import render_cadence
from cadence.cadence_select import draw_final
from cadence.cadence_template import load_cadence_template
from common.constants import (
    CADENCE_FINAL_FAMILY_PATH,
    CADENCE_TELL_TRILL,
    CADENCE_TEMPLATES_PATH,
    CADENCE_TEMPLATES_SELF_PREPARED,
    CADENCE_WEIGHT_PATH,
)
from common.domain import CadenceSpec, HarmonicGrid, Note
from planner.cadence_planner import _tells_for
from planner.harmonic_planner_cadence import _cadence_bar_protos
from planner.harmonic_planner_resolve import resolve_protos
from theory.metre import bar_length

_EVERY_METRE: list[tuple[int, int]] = [
    (3, 4), (3, 8), (9, 8), (6, 4), (3, 2), (4, 4), (2, 2), (2, 4), (6, 8)]
_A_MINOR_TONIC_PC: int = 9
_G_SHARP_PC: int = 8
_SOPRANO: int = 0
_BASS: int = 1
# Interval classes above the bass a two-voice close may sound without preparation: unison/octave,
# minor/major third, perfect fifth, minor/major sixth.
_CONSONANT: frozenset[int] = frozenset({0, 3, 4, 7, 8, 9})
_PERFECT: frozenset[int] = frozenset({0, 7})
_LEADING_TONE_DEGREE: int = 7
_TONIC_DEGREE: int = 1
_SEMITONE: int = 1


def _spec(template: str, third: str, octaves: list[int]) -> CadenceSpec:
    return CadenceSpec(
        bar=2, cadence_type="IAC", local_key="Am", suspension=None, bars=2,
        octaves={_SOPRANO: octaves, _BASS: [3, 3, 3]}, template=template,
        slot="final", weight="full", soprano_close="tenth", voicing="tenth", third_quality=third,
    )


def _grid(spec: CadenceSpec, metre: tuple[int, int]) -> HarmonicGrid:
    protos = [p for b in range(spec.bar - spec.bars + 1, spec.bar + 1)
              for p in _cadence_bar_protos(bar=b, cadence=spec, metre=metre)]
    return HarmonicGrid(slots=tuple(resolve_protos(protos=protos)))


def _render(template: str, third: str, octaves: list[int], metre: tuple[int, int]) -> list[Note]:
    spec = _spec(template=template, third=third, octaves=octaves)
    return render_cadence(spec=spec, metre=metre, templates_path=CADENCE_TEMPLATES_PATH,
                          harmonic_grid=_grid(spec=spec, metre=metre))


def _tenth(third: str, metre: tuple[int, int]) -> list[Note]:
    return _render(template="final_tenth", third=third, octaves=[5, 4, 5, 5], metre=metre)


def _line(notes: list[Note], voice: int) -> list[Note]:
    return sorted((n for n in notes if n.voice == voice), key=lambda n: n.onset)


def _sounding(line: list[Note], onset: Fraction) -> Note:
    """The note of *line* sounding at *onset*: its last attack at or before it."""
    attacked = [n for n in line if n.onset <= onset]
    assert attacked, f"voice silent at {onset}"
    return attacked[-1]


def _leading_tone_left_by_leap(notes: list[Note]) -> bool:
    """True when the soprano sounds degree 7 and its NEXT note is anything but the tonic a semitone
    above -- the #0402 defect."""
    soprano = _line(notes, _SOPRANO)
    return any(a.degree == _LEADING_TONE_DEGREE
               and not (b.degree == _TONIC_DEGREE and b.pitch - a.pitch == _SEMITONE)
               for a, b in zip(soprano, soprano[1:]))


def _dissonant_verticals(notes: list[Note]) -> list[Fraction]:
    """Onsets where the soprano stands a dissonance above the bass sounding under it."""
    soprano, bass = _line(notes, _SOPRANO), _line(notes, _BASS)
    onsets = sorted({n.onset for n in soprano} | {n.onset for n in bass})
    return [t for t in onsets
            if (_sounding(soprano, t).pitch - _sounding(bass, t).pitch) % 12 not in _CONSONANT]


def _parallel_perfects(notes: list[Note]) -> list[Fraction]:
    """Onsets reached by a perfect interval from the same perfect interval, both voices moving the
    same way."""
    soprano, bass = _line(notes, _SOPRANO), _line(notes, _BASS)
    onsets = sorted({n.onset for n in soprano} | {n.onset for n in bass})
    out: list[Fraction] = []
    for t0, t1 in zip(onsets, onsets[1:]):
        s0, b0 = _sounding(soprano, t0).pitch, _sounding(bass, t0).pitch
        s1, b1 = _sounding(soprano, t1).pitch, _sounding(bass, t1).pitch
        i0, i1 = (s0 - b0) % 12, (s1 - b1) % 12
        if i0 != i1 or i0 not in _PERFECT or s0 == s1 or b0 == b1:
            continue
        if (s1 > s0) == (b1 > b0):
            out.append(t1)
    return out


# ---------------------------------------------------------------------------
# The leading tone resolves; the old surface leapt away from it
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("metre", _EVERY_METRE)
@pytest.mark.parametrize("third", ["minor", "major"])
def check_the_tenth_close_resolves_its_leading_tone_before_the_third(
    metre: tuple[int, int], third: str,
) -> None:
    """In every metre and both thirds, spelled on the planner's grid: the soprano is 1-7-1-3, its 7 is
    the raised leading tone, and it moves up ONE semitone to the tonic before the third arrives."""
    notes = _tenth(third=third, metre=metre)
    soprano = _line(notes, _SOPRANO)
    assert [n.degree for n in soprano] == [1, 7, 1, 3], (metre, third)
    assert soprano[1].pitch % 12 == _G_SHARP_PC, (metre, third, soprano[1].pitch)
    assert not _leading_tone_left_by_leap(notes), (metre, third, [n.pitch for n in soprano])
    expected_third: int = 4 if third == "major" else 3
    assert (soprano[-1].pitch - _A_MINOR_TONIC_PC) % 12 == expected_third, (metre, third)


@pytest.mark.parametrize(("third", "leap"), [("minor", 4), ("major", 5)])
def check_the_pre_0402_tenth_surface_is_rejected(third: str, leap: int) -> None:
    """MUST REJECT the surface #0402 names: final_neighbour drawn as an IAC -- the renderer swaps its
    last 1 for a 3 -- leaves G# by a diminished fourth to C, or by a perfect fourth to C#."""
    notes = _render(template="final_neighbour", third=third, octaves=[5, 4, 5], metre=(3, 4))
    soprano = _line(notes, _SOPRANO)
    assert [n.degree for n in soprano] == [1, 7, 3]
    assert soprano[2].pitch - soprano[1].pitch == leap
    assert _leading_tone_left_by_leap(notes)


# ---------------------------------------------------------------------------
# Every vertical consonant; no parallel perfects
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("metre", _EVERY_METRE)
@pytest.mark.parametrize("third", ["minor", "major"])
def check_every_vertical_of_the_tenth_close_is_consonant(
    metre: tuple[int, int], third: str,
) -> None:
    """Fifth, major third, octave, tenth -- nothing to prepare, so the composta refutation (an
    unprepared dissonance as a suspension-less final) cannot apply."""
    notes = _tenth(third=third, metre=metre)
    assert _dissonant_verticals(notes) == [], (metre, third)


def check_a_fourth_over_the_tonic_is_rejected() -> None:
    """MUST REJECT: the same close with its resolution replaced by D, a fourth over the tonic bass."""
    notes = _tenth(third="minor", metre=(4, 4))
    soprano = _line(notes, _SOPRANO)
    bad = [replace(n, pitch=n.pitch + 5) if n is soprano[2] else n for n in notes]
    assert _dissonant_verticals(bad) == [soprano[2].onset]


@pytest.mark.parametrize("metre", _EVERY_METRE)
@pytest.mark.parametrize("third", ["minor", "major"])
def check_the_tenth_close_approaches_no_perfect_interval_in_parallel(
    metre: tuple[int, int], third: str,
) -> None:
    """1 -> 7 moves contrary to the bass 4 -> 5, 7 -> 1 reaches the octave from a third, and the
    tenth is reached obliquely over the held tonic."""
    assert _parallel_perfects(_tenth(third=third, metre=metre)) == [], (metre, third)


def check_the_refuted_bespoke_1_2_3_soprano_is_rejected() -> None:
    """MUST REJECT the land_3 comment's first refutation: soprano C D E over bass F G C is a fifth to
    a fifth with both voices rising."""
    half = Fraction(1, 2)
    notes = [
        Note(pitch=72, onset=Fraction(0), duration=half, voice=_SOPRANO, degree=1),
        Note(pitch=74, onset=half, duration=half, voice=_SOPRANO, degree=2),
        Note(pitch=76, onset=Fraction(1), duration=Fraction(1), voice=_SOPRANO, degree=3),
        Note(pitch=53, onset=Fraction(0), duration=half, voice=_BASS, degree=4),
        Note(pitch=55, onset=half, duration=half, voice=_BASS, degree=5),
        Note(pitch=48, onset=Fraction(1), duration=Fraction(1), voice=_BASS, degree=1),
    ]
    assert _parallel_perfects(notes) == [half]


# ---------------------------------------------------------------------------
# The template: the neighbour's bass, one rhythm rule, every metre
# ---------------------------------------------------------------------------


def _metres_of(name: str) -> set[str]:
    data: dict = yaml.safe_load(CADENCE_TEMPLATES_PATH.read_text(encoding="ascii"))
    return set(data[name])


def check_the_tenth_close_covers_every_metre_the_neighbour_does() -> None:
    """The family draw picks among the land_3 closes AVAILABLE in the metre; a metre the tenth close
    missed would silently change which close every seed in it draws."""
    assert _metres_of("final_neighbour") <= _metres_of("final_tenth")


@pytest.mark.parametrize("metre", _EVERY_METRE)
def check_the_tenth_close_keeps_the_neighbour_s_bass_and_lands_on_the_downbeat(
    metre: tuple[int, int],
) -> None:
    """The bass is final_neighbour's verbatim, so the grid's harmonic rhythm (read from the bass,
    #0393) cannot move. The resolution starts on the final bar's downbeat, and the third -- the
    last note -- is never shorter than it."""
    tenth = load_cadence_template(templates_path=CADENCE_TEMPLATES_PATH, name="final_tenth",
                                  metre=metre)
    neighbour = load_cadence_template(templates_path=CADENCE_TEMPLATES_PATH,
                                      name="final_neighbour", metre=metre)
    assert tenth.bass == neighbour.bass, metre
    assert tenth.soprano.degrees == (1, 7, 1, 3)
    assert tenth.soprano.durations[:2] == neighbour.soprano.durations[:2], metre
    resolution_onset: Fraction = sum(tenth.soprano.durations[:2], Fraction(0))
    assert resolution_onset == bar_length(metre=metre), metre
    assert tenth.soprano.durations[3] >= tenth.soprano.durations[2], metre
    assert "final_tenth" in CADENCE_TEMPLATES_SELF_PREPARED


# ---------------------------------------------------------------------------
# The family registration, and the trill that must not reach it
# ---------------------------------------------------------------------------


def check_the_family_draws_final_tenth_as_its_plain_tenth_close() -> None:
    family = load_final_family(CADENCE_FINAL_FAMILY_PATH)
    tenth = [c for c in family.soprano_by_landing[3] if c.close == "tenth"]
    assert len(tenth) == 1
    assert tenth[0].template == "final_tenth"
    assert tenth[0].suspension is False and tenth[0].figure is None


@pytest.mark.parametrize("metre", [(4, 4), (3, 4)])
def check_the_cadential_trill_never_reaches_the_tenth_close(metre: tuple[int, int]) -> None:
    """The trill SIGN is anchored on the soprano's penultimate note, which on final_tenth is the
    resolution over the TONIC -- the wrong place. What keeps it out is `_tells_for`'s PAC-only gate:
    every drawn final_tenth is an IAC and carries no trill, while the SAME draw relabelled PAC does,
    so the gate is shown to be live rather than vacuously passed."""
    family = load_final_family(CADENCE_FINAL_FAMILY_PATH)
    weight = load_weight_model(CADENCE_WEIGHT_PATH)
    available = templates_for_metre(CADENCE_TEMPLATES_PATH, metre)
    drawn = [d for mode in ("major", "minor") for v in range(600)
             for d in [draw_final(family=family, weight_model=weight, profile_name="authentic",
                                  mode=mode, available=available, variant=v)]
             if d.template == "final_tenth"]
    assert drawn, f"no final_tenth drawn in {metre} -- the check would test nothing"
    is_triple: bool = metre[0] == 3
    for d in drawn:
        assert d.cadence_type == "IAC", d
        assert CADENCE_TELL_TRILL not in _tells_for(
            draw=d, weight_model=weight, is_triple=is_triple, suspension=None), d
    assert CADENCE_TELL_TRILL in _tells_for(
        draw=replace(drawn[0], cadence_type="PAC"), weight_model=weight, is_triple=is_triple,
        suspension=None)
