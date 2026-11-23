"""The cantus variation Form's pieces (docs/Tier3_Design/partite_genre.md): the beat-rate harmonisation of a given
tune and its cadential six-four, the ornament, the answering rhythm (syncopated and struck), the
prepared ties, the tune-raise gate, and the walk's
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
from composition_model.cantus_answer_rhythm import answering_attacks, answering_weights
from composition_model.cantus_beat_grid import _beat_root, beat_grid
from composition_model.cantus_ornament import QUAVER, ornament
from composition_model.cantus_ties import prepared_ties
from composition_model.cantus_joint import avoiding, joint_double
from composition_model.cantus_variation_render import TOP_MEAN, tune, tune_base
from composition_model.cantus_variation_rows import _harmonisations, _misfit
from counterpoint.cs_build_table import cs_figure_table
from subject_generator.subject_dcp_bridge import resolve_slots
from subject_generator.subject_dcp_frame import PRIZES_MANIFEST, frame_dirname, library_root
from subject_generator.subject_dcp_render import pair_from_survivor
from subject_generator.subject_dcp_tune_raises import keeps_tune_raises
from theory.grid_harmony import slot_at
from weave.weave_note import Placed

_METRE: tuple[int, int] = (3, 4)
_BEAT: Fraction = Fraction(1, 4)
_BAR: Fraction = Fraction(*_METRE)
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
                           mode="minor", metre=_METRE, bars=8, harmonic_rhythm="bar", pickup=0, prolong=False)


def _grid(pair: GeneratedSubjectPair, *, bass_led: bool = False) -> HarmonicGrid:
    skeleton = _skeletons(pair)[0]
    return beat_grid(pair=pair, skeletons=(skeleton,), bass_led=(bass_led,), key=_KEY, metre=_METRE, cadences=[],
                     total=sum(pair.subject_durations, Fraction(0)))


_C_SHARP: int = 1


def _last_bar_beats(pair: GeneratedSubjectPair, grid: HarmonicGrid) -> list[frozenset[int]]:
    end: Fraction = sum(pair.subject_durations, Fraction(0))
    return [slot_at(grid=grid, onset=end - Fraction(*_METRE) + _BEAT * b).chord_pcs for b in range(_METRE[0])]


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
    notes = tune(pair=pair, key=_KEY, base=tune_base(pair=pair, key=_KEY, mean=TOP_MEAN, compass=(0, 127)), start=Fraction(0), voice=0)
    alteration = pair.subject_alteration or [0] * len(pair.subject_degrees)
    for b in range(int(sum(pair.subject_durations, Fraction(0)) / _BEAT)):
        t = _BEAT * b
        i = max(j for j, s in enumerate(starts) if s <= t)
        if alteration[i] > 0:
            continue
        assert notes[i].pitch % 12 in slot_at(grid=grid, onset=t).chord_pcs, f"beat {b + 1}: the chord drops the tune"


def check_a_bass_led_tune_ending_on_the_dominant_half_closes(pair) -> None:
    """Scarborough ends on A held a bar over i: in the bass, beat 1 keeps i (the cadential six-four) and beats 2-3
    take V, its C sharp sounding -- the section half-closes into the next variation's tonic (S12.2)."""
    first, *rest = _last_bar_beats(pair, _grid(pair, bass_led=True))
    assert _C_SHARP not in first and all(_C_SHARP in pcs for pcs in rest), (first, rest)


def check_a_tune_on_top_keeps_the_tonic_under_its_last_note(pair) -> None:
    """MUST REJECT the six-four's V where the tune is on top: its A is the fifth of a root-position i."""
    assert all(_C_SHARP not in pcs for pcs in _last_bar_beats(pair, _grid(pair)))


# --- the harmonisations and their choice ------------------------------------------------------------

def check_scarborough_admits_only_skeletons_that_license_its_b_natural(pair) -> None:
    for skeleton in _skeletons(pair):
        assert skeleton[6:] == ("V", "i"), f"{skeleton}: bar 7's B natural needs the dominant"


def check_the_preference_puts_unused_before_reused(pair) -> None:
    a, b = ("i", "III", "V", "VI", "iv", "i", "V", "i"), ("i", "III", "V", "i", "iv", "i", "V", "i")
    assert _misfit(skeleton=b, tune="top", last=False, arrival=pair.subject_degrees[-1], used=[a]) < _misfit(
        skeleton=a, tune="top", last=False, arrival=pair.subject_degrees[-1], used=[a])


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
    plain = tune(pair=pair, key=_KEY, base=tune_base(pair=pair, key=_KEY, mean=TOP_MEAN, compass=(0, 127)), start=Fraction(0), voice=0)
    florid = ornament(tune=plain, key=_KEY, grid=grid, beat=_BEAT, bar=_BAR)
    at = {p.onset: p.pitch for p in florid}
    assert all(at[n.onset] == n.pitch for n in plain)
    assert sum(p.duration for p in florid) == sum(n.duration for n in plain)
    assert len(florid) > len(plain)


def check_the_ornament_leaves_a_figured_note_as_written(pair) -> None:
    """A dotted quaver and a semiquaver are figuration already (partite_genre.md S13.5): they stand, onset and length,
    and the crotchet after them is filled."""
    plain = tune(pair=pair, key=_KEY, base=tune_base(pair=pair, key=_KEY, mean=TOP_MEAN, compass=(0, 127)), start=Fraction(0), voice=0)
    dotted, semi = Fraction(3, 16), QUAVER / 2
    figured = [replace(plain[0], duration=dotted), replace(plain[1], onset=dotted, duration=semi),
               replace(plain[2], onset=_BEAT, duration=_BEAT)]
    florid = ornament(tune=figured, key=_KEY, grid=_grid(pair), beat=_BEAT, bar=_BAR)
    assert [(p.onset, p.duration, p.pitch) for p in florid[:2]] == [
        (n.onset, n.duration, n.pitch) for n in figured[:2]]
    assert [p.onset for p in florid[2:]] == [_BEAT, _BEAT + QUAVER]


def _cells(onsets: list[Fraction]) -> list[Placed]:
    """A figured tune's repeated cell (partite_genre.md S13.6) -- D (crotchet), F (dotted quaver), F (semiquaver) --
    at each onset."""
    dotted, semi = Fraction(3, 16), QUAVER / 2
    return [n for t in onsets for n in (_placed(62, t, _BEAT), _placed(65, t + _BEAT, dotted),
                                        _placed(65, t + _BEAT + dotted, semi))]


def _fill_after_each_d(florid: list[Placed], onsets: list[Fraction]) -> list[int]:
    at: dict[Fraction, int] = {p.onset: p.pitch for p in florid}
    return [at[t + QUAVER] for t in onsets]


def check_a_repeated_cell_is_never_filled_the_same_way_three_times_running(pair) -> None:
    """S13.7: three copies within a bar take different fills in turn; no two neighbours match."""
    onsets = [Fraction(0), Fraction(1, 2), Fraction(1)]
    fills = _fill_after_each_d(ornament(tune=_cells(onsets), key=_KEY, grid=_grid(pair), beat=_BEAT, bar=_BAR),
                               onsets)
    assert fills[0] != fills[1] and fills[1] != fills[2], f"the fills {fills} loop"


def check_a_cell_recurring_after_a_bar_takes_the_default_fill_again(pair) -> None:
    onsets = [Fraction(0), _BAR * 2]
    fills = _fill_after_each_d(ornament(tune=_cells(onsets), key=_KEY, grid=_grid(pair), beat=_BEAT, bar=_BAR),
                               onsets)
    assert fills[0] == fills[1]


def check_the_ornament_refuses_a_plain_note_off_the_quaver_grid(pair) -> None:
    """Must REJECT a crotchet seated on a semiquaver: its span cannot be filled in quavers from its onset."""
    plain = tune(pair=pair, key=_KEY, base=tune_base(pair=pair, key=_KEY, mean=TOP_MEAN, compass=(0, 127)), start=Fraction(0), voice=0)
    bad = [replace(plain[0], duration=QUAVER / 2), replace(plain[1], onset=QUAVER / 2, duration=_BEAT)]
    with pytest.raises(AssertionError, match="starts off the quaver grid"):
        ornament(tune=bad, key=_KEY, grid=_grid(pair), beat=_BEAT, bar=_BAR)


# --- the answering rhythm and its ties ---------------------------------------------------------------------

def check_a_syncopated_beat_never_strikes_its_downbeat() -> None:
    weights = answering_weights(tune_row=1, strike=False, table=cs_figure_table())
    assert weights and all(p[0] != 0 for p in weights)


def check_a_struck_beat_always_strikes_its_downbeat() -> None:
    weights = answering_weights(tune_row=1, strike=True, table=cs_figure_table())
    assert weights and all(p[0] == 0 for p in weights)


def _beats(pair: GeneratedSubjectPair) -> list[Fraction]:
    return [_BEAT * b for b in range(int(sum(pair.subject_durations, Fraction(0)) / _BEAT))]


def check_the_struck_answering_rhythm_strikes_every_beat(pair) -> None:
    """The variation after the syncopated one: every beat struck, so it never repeats the syncopated cell (S12.1)."""
    attacks = set(answering_attacks(pair=pair, metre=_METRE, start=Fraction(0), seed=1000, syncopated=False))
    assert all(t in attacks for t in _beats(pair))
    assert len(attacks) > len(_beats(pair)), "the struck rhythm only strikes the beats -- it answers nothing"


def check_the_syncopated_rhythm_ties_over_the_tunes_beats(pair) -> None:
    """MUST REJECT a struck beat where the syncopated line meets a tune attack (past the first)."""
    attacks = set(answering_attacks(pair=pair, metre=_METRE, start=Fraction(0), seed=1000, syncopated=True))
    struck = {sum(pair.subject_durations[:i], Fraction(0)) for i in range(1, len(pair.subject_durations))}
    assert not any(t in attacks for t in _beats(pair)[1:] if t in struck)


def check_a_note_tied_over_a_beat_takes_that_beats_chord(pair) -> None:
    grid = _grid(pair)
    g = AreaGrid(onsets=(Fraction(3, 16), Fraction(5, 16)), durations=(Fraction(1, 8), Fraction(1, 4)),
                 pulls=(False, False), hard=(False, False), sounds=(True, True))
    tied = prepared_ties(g=g, grid=grid, beat=_BEAT)
    assert tied.avoid is not None and tied.avoid[0], "the note held over beat 2 is unconstrained"
    assert tied.avoid[1], "the note held over beat 3 is unconstrained"
    free = prepared_ties(g=replace(g, durations=(Fraction(1, 16), Fraction(1, 16))), grid=grid, beat=_BEAT)
    assert free.avoid == (frozenset(), frozenset())


# --- the joint -------------------------------------------------------------------------------------------------

def _placed(pitch: int, onset: Fraction, duration: Fraction) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=duration, voice=1, degree=1, role="tune", prov="test",
                  local_key=_KEY)


def check_a_joint_landing_in_octaves_forbids_doubling_the_note_into_it() -> None:
    """Bars 40-41: the walk closes on D4 and the other part's next note is D3, so the A3 sounding into the joint
    may not be doubled -- A4/A3 -> D4/D3 would be the octave."""
    end = Fraction(3, 4)
    others = [_placed(57, Fraction(5, 8), Fraction(1, 8)), _placed(50, end, Fraction(1, 8))]
    assert joint_double(others=others, end=end, close=62) == 9


def check_a_joint_not_in_octaves_forbids_nothing() -> None:
    """MUST REJECT a constraint where the joint lands on a third (close F4 over D3), or nothing follows."""
    end = Fraction(3, 4)
    others = [_placed(57, Fraction(5, 8), Fraction(1, 8)), _placed(50, end, Fraction(1, 8))]
    assert joint_double(others=others, end=end, close=65) is None
    assert joint_double(others=others, end=end, close=None) is None
    assert joint_double(others=others[:1], end=end, close=62) is None


def check_the_forbidden_note_is_its_degree_on_the_last_beat_only(pair) -> None:
    area = KeyArea(key=_KEY, start=Fraction(0), end=Fraction(3, 4))
    g = avoiding(g=walk_grid(area=area, grid=_grid(pair), beat=_BEAT), pc=9, key=_KEY, last_beat=Fraction(1, 2))
    assert g.avoid is not None
    assert all((5 in a) == (o >= Fraction(1, 2)) for o, a in zip(g.onsets, g.avoid)), g.avoid


# --- the walk's grids --------------------------------------------------------------------------------------

def check_the_walk_grid_still_walks_quavers_by_default(pair) -> None:
    area = KeyArea(key=_KEY, start=Fraction(0), end=Fraction(3, 4))
    g = walk_grid(area=area, grid=_grid(pair), beat=_BEAT)
    assert set(g.durations) == {WALK_UNIT} and len(g.onsets) == 6


def check_the_walk_grid_walks_crotchets_at_a_beat_unit(pair) -> None:
    area = KeyArea(key=_KEY, start=Fraction(0), end=Fraction(3, 4))
    g = walk_grid(area=area, grid=_grid(pair), beat=_BEAT, unit=_BEAT)
    assert g.durations == (_BEAT,) * 3 and all(g.hard)
