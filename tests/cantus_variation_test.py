"""The cantus variation Form's pieces (docs/Tier3_Design/partite_genre.md): the beat-rate harmonisation of a given
tune, the ornament, the answering (syncopated) rhythm, the prepared ties, the tune-raise gate, and the walk's
crotchet grid. The tune is the committed 8-bar Scarborough row, rebuilt from its manifest exactly as the import's
merge rebuilds rows (`subject_dcp_render.pair_from_survivor`): no solver runs here.
"""
from dataclasses import replace
from fractions import Fraction

import pytest
import yaml

from accompany.accompany_frame import KeyArea
from accompany.accompany_grids import WALK_UNIT, walk_grid
from accompany.accompany_line import AreaGrid
from common.domain import GeneratedSubjectPair, HarmonicGrid, Subject
from composition_model.cantus_answer_rhythm import answering_weights
from composition_model.cantus_beat_grid import _beat_root, beat_grid
from composition_model.cantus_ornament import QUAVER, ornament
from composition_model.cantus_ties import prepared_ties
from composition_model.cantus_variation_render import TOP_MEAN, tune, tune_base
from composition_model.cantus_variation_rows import _harmonisations, _misfit
from counterpoint.cs_build_table import cs_figure_table
from subject_generator.subject_dcp_bridge import resolve_slots
from subject_generator.subject_dcp_frame import PRIZES_MANIFEST, frame_dirname, library_root
from subject_generator.subject_dcp_render import pair_from_survivor
from subject_generator.subject_dcp_tune_raises import keeps_tune_raises
from theory.grid_harmony import slot_at

_METRE: tuple[int, int] = (3, 4)
_BEAT: Fraction = Fraction(1, 4)
_KEY: str = "Dm"
_STEM: str = "import_scarborough8_00"


@pytest.fixture(name="pair", scope="module")
def _pair() -> GeneratedSubjectPair:
    path = library_root("imported") / frame_dirname(metre=_METRE, bars=8, harmonic_rhythm="bar",
                                                    invertible=False) / PRIZES_MANIFEST
    if not path.is_file():
        pytest.skip(f"no imported frame at {path}")
    manifest: dict = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    row: dict = next(r for r in manifest["subjects"] if r["stem"] == _STEM)
    pair, _brief = pair_from_survivor(row=row, frame=manifest["frame"])
    return pair


def _skeletons(pair: GeneratedSubjectPair) -> tuple[tuple[str, ...], ...]:
    return _harmonisations(degrees=tuple(pair.subject_degrees), levels=tuple(pair.subject_pitch_levels),
                           durations=tuple(pair.subject_durations),
                           alteration=None if pair.subject_alteration is None else tuple(pair.subject_alteration),
                           mode="minor", metre=_METRE, bars=8, harmonic_rhythm="bar")


def _grid(pair: GeneratedSubjectPair) -> HarmonicGrid:
    skeleton = _skeletons(pair)[0]
    return beat_grid(pair=pair, skeletons=(skeleton,), key=_KEY, metre=_METRE, cadences=[],
                     total=sum(pair.subject_durations, Fraction(0)))


# --- the beat-rate harmonisation ---------------------------------------------------------------------

def check_a_beat_keeps_the_bar_chord_that_holds_its_note() -> None:
    assert _beat_root(tune=3, raised=False, bar=1, nxt=5, mode="minor") == 1


def check_a_raised_note_keeps_the_bar_chord_that_licenses_it() -> None:
    assert _beat_root(tune=6, raised=True, bar=5, nxt=1, mode="minor") == 5


def check_a_passing_note_takes_the_next_bar_chord_when_it_holds_it() -> None:
    assert _beat_root(tune=4, raised=False, bar=1, nxt=4, mode="minor") == 4


def check_a_passing_note_never_takes_a_diminished_triad() -> None:
    """Must REJECT ii (the minor supertonic, diminished) for degree 4 over a bar of V with no next bar."""
    assert _beat_root(tune=4, raised=False, bar=5, nxt=None, mode="minor") != 2


def check_a_natural_seventh_never_takes_the_minor_dominant() -> None:
    """Must REJECT the next bar's V for a tune's natural 7th in minor: the dominant is spelled major, so its third
    is the raised 7th (a tune C under A-major in D minor, Scarborough bar 6 beat 3)."""
    assert _beat_root(tune=7, raised=False, bar=6, nxt=5, mode="minor") != 5


def check_every_beat_chord_holds_the_tunes_note_unless_raised(pair) -> None:
    grid = _grid(pair)
    starts = [sum(pair.subject_durations[:i], Fraction(0)) for i in range(len(pair.subject_durations))]
    notes = tune(pair=pair, key=_KEY, base=tune_base(pair=pair, key=_KEY, mean=TOP_MEAN), start=Fraction(0), voice=0)
    alteration = pair.subject_alteration or [0] * len(pair.subject_degrees)
    for b in range(int(sum(pair.subject_durations, Fraction(0)) / _BEAT)):
        t = _BEAT * b
        i = max(j for j, s in enumerate(starts) if s <= t)
        if alteration[i] > 0:
            continue
        assert notes[i].pitch % 12 in slot_at(grid=grid, onset=t).chord_pcs, f"beat {b + 1}: the chord drops the tune"


# --- the harmonisations and their choice ------------------------------------------------------------

def check_scarborough_admits_only_skeletons_that_license_its_b_natural(pair) -> None:
    for skeleton in _skeletons(pair):
        assert skeleton[6:] == ("V", "i"), f"{skeleton}: bar 7's B natural needs the dominant"


def check_the_preference_puts_unused_before_reused(pair) -> None:
    a, b = ("i", "III", "V", "VI", "iv", "i", "V", "i"), ("i", "III", "V", "i", "iv", "i", "V", "i")
    assert _misfit(skeleton=b, tune="top", last=False, pair=pair, used=[a]) < _misfit(
        skeleton=a, tune="top", last=False, pair=pair, used=[a])


# --- the tune-raise gate ---------------------------------------------------------------------------------

def _subject(pair: GeneratedSubjectPair) -> Subject:
    return Subject(degrees=tuple(pair.subject_degrees), pitch_levels=tuple(pair.subject_pitch_levels),
                   durations=tuple(pair.subject_durations), alteration=tuple(pair.subject_alteration),
                   zones=None, gesture="given tune", home_key="Am", metre=_METRE)


def check_the_gate_refuses_vi_beside_the_raised_sixth(pair) -> None:
    """Must REJECT Bob's B-flat/B: VI (a B-flat chord in D) in bar 6 beside the tune's B natural in bar 7."""
    slots = resolve_slots(home_key="Am", skeleton=["i", "III", "V", "VI", "iv", "VI", "V", "i"], n_bars=8, metre=_METRE)
    assert not keeps_tune_raises(subject=_subject(pair), slots=tuple(slots))


def check_the_gate_refuses_a_slot_that_does_not_license_the_raise(pair) -> None:
    """Must REJECT III under the raised 6th: the checker's unwarranted_chromatic."""
    slots = resolve_slots(home_key="Am", skeleton=["i", "III", "V", "i", "iv", "i", "III", "V"], n_bars=8, metre=_METRE)
    assert not keeps_tune_raises(subject=_subject(pair), slots=tuple(slots))


def check_the_gate_admits_the_dominant_under_the_raise(pair) -> None:
    slots = resolve_slots(home_key="Am", skeleton=["i", "III", "V", "i", "iv", "i", "V", "i"], n_bars=8, metre=_METRE)
    assert keeps_tune_raises(subject=_subject(pair), slots=tuple(slots))


# --- the ornament -------------------------------------------------------------------------------------------

def check_the_ornament_keeps_every_tune_note_on_its_onset(pair) -> None:
    grid = _grid(pair)
    plain = tune(pair=pair, key=_KEY, base=tune_base(pair=pair, key=_KEY, mean=TOP_MEAN), start=Fraction(0), voice=0)
    florid = ornament(tune=plain, key=_KEY, grid=grid, beat=_BEAT)
    at = {p.onset: p.pitch for p in florid}
    assert all(at[n.onset] == n.pitch for n in plain)
    assert sum(p.duration for p in florid) == sum(n.duration for n in plain)
    assert len(florid) > len(plain)


def check_the_ornament_refuses_a_tune_off_the_quaver_grid(pair) -> None:
    """Must REJECT a semiquaver tune note: the fill is a quaver grid."""
    plain = tune(pair=pair, key=_KEY, base=tune_base(pair=pair, key=_KEY, mean=TOP_MEAN), start=Fraction(0), voice=0)
    bad = [replace(plain[0], duration=QUAVER / 2)]
    with pytest.raises(AssertionError):
        ornament(tune=bad, key=_KEY, grid=_grid(pair), beat=_BEAT)


# --- the answering rhythm and its ties ---------------------------------------------------------------------

def check_a_syncopated_beat_never_strikes_its_downbeat() -> None:
    weights = answering_weights(tune_row=1, strike=False, table=cs_figure_table())
    assert weights and all(p[0] != 0 for p in weights)


def check_a_struck_beat_always_strikes_its_downbeat() -> None:
    weights = answering_weights(tune_row=1, strike=True, table=cs_figure_table())
    assert weights and all(p[0] == 0 for p in weights)


def check_a_note_tied_over_a_beat_takes_that_beats_chord(pair) -> None:
    grid = _grid(pair)
    g = AreaGrid(onsets=(Fraction(3, 16), Fraction(5, 16)), durations=(Fraction(1, 8), Fraction(1, 4)),
                 pulls=(False, False), hard=(False, False), sounds=(True, True))
    tied = prepared_ties(g=g, grid=grid, beat=_BEAT)
    assert tied.avoid is not None and tied.avoid[0], "the note held over beat 2 is unconstrained"
    assert tied.avoid[1], "the note held over beat 3 is unconstrained"
    free = prepared_ties(g=replace(g, durations=(Fraction(1, 16), Fraction(1, 16))), grid=grid, beat=_BEAT)
    assert free.avoid == (frozenset(), frozenset())


# --- the walk's grids --------------------------------------------------------------------------------------

def check_the_walk_grid_still_walks_quavers_by_default(pair) -> None:
    area = KeyArea(key=_KEY, start=Fraction(0), end=Fraction(3, 4))
    g = walk_grid(area=area, grid=_grid(pair), beat=_BEAT)
    assert set(g.durations) == {WALK_UNIT} and len(g.onsets) == 6


def check_the_walk_grid_walks_crotchets_at_a_beat_unit(pair) -> None:
    area = KeyArea(key=_KEY, start=Fraction(0), end=Fraction(3, 4))
    g = walk_grid(area=area, grid=_grid(pair), beat=_BEAT, unit=_BEAT)
    assert g.durations == (_BEAT,) * 3 and all(g.hard)
